#!/usr/bin/env python3
"""Shop scenarios: the operations of a web shop, with MariaDB and Memcached behind the resolvers.

Starts the stack with BENCH_SCHEMA=shop (the YAML schema plus config/graphql-shop) and the two
backends, per runtime configuration, then runs three passes:

  1. equivalence - the same requests to every variant, the responses are compared
  2. metrics     - per scenario, sequential requests with changing variables, the variants
                   interleaved; CPU time, time waiting for MariaDB/Memcached, round trips and
                   peak heap come from the X-Bench-* response headers
  3. mix         - wrk with a weighted mix of all scenarios (scripts/shop-mix.lua), one variant
                   at a time

  scripts/shop.py --out results/shop                      # OPcache, and OPcache + preload + JIT
  scripts/shop.py --configs preload-jit --workers 8 --duration 30

Scenarios: home (categories and top sellers from Memcached, cart of the visitor), listing (a page
of a category), product (product, reviews with authors, related products), search, account
(orders with their items, fields guarded by an access expression), cart-add (mutation, Memcached),
checkout (mutation, one transaction).
"""
import argparse, hashlib, http.client, json, math, os, random, re, statistics as st, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from ladder import wait_ready  # noqa: E402
from matrix import CONFIGS, PORTS  # noqa: E402

QUERIES = os.path.join(ROOT, 'queries', 'shop')
MATERIALS = ['Aluminium', 'Carbon', 'Steel', 'Wooden', 'Leather', 'Cotton', 'Ceramic', 'Glass', 'Rubber', 'Titanium']
KINDS = ['case', 'bracket', 'cable', 'panel', 'frame', 'handle', 'cover', 'adapter', 'mount', 'sensor']
SORTS = ['RATING', 'PRICE_ASC', 'PRICE_DESC', 'NEWEST']
CONFIG_LABEL = {'no-opcache': 'no OPcache', 'opcache': 'OPcache', 'preload': 'OPcache + preload', 'jit': 'OPcache + JIT',
                'preload-jit': 'OPcache + preload + JIT'}
VARIANT_LABEL = {'baseline': '`master`', 'optimized': 'this branch', 'cached': '+ document cache'}


def product(rng):
    """Log-uniform over the 5000 products: a few of them get most of the traffic."""
    return str(int(math.exp(rng.random() * math.log(5000))))


def search_term(rng):
    pick = rng.randrange(3)
    if pick == 0:
        return rng.choice(MATERIALS)
    if pick == 1:
        return rng.choice(KINDS)
    return rng.choice(MATERIALS) + ' ' + rng.choice(KINDS)


# name -> (variables, signed-in customer or None); reads first, the mutations last
SCENARIOS = {
    'home': lambda rng: ({}, rng.randrange(1, 1501) if rng.randrange(3) == 0 else None),
    'listing': lambda rng: ({'category': str(rng.randrange(11, 61)), 'first': 24, 'offset': 24 * rng.randrange(3), 'sort': rng.choice(SORTS)}, None),
    'product': lambda rng: ({'id': product(rng)}, None),
    'search': lambda rng: ({'term': search_term(rng)}, None),
    'account': lambda rng: ({}, rng.randrange(1, 1001)),
    'cart-add': lambda rng: ({'product': product(rng), 'quantity': rng.randrange(1, 4)}, rng.randrange(1001, 1501)),
    'checkout': lambda rng: ({'input': {'lines': [{'productId': product(rng), 'quantity': rng.randrange(1, 3)} for _ in range(rng.randrange(1, 4))]}},
                             rng.randrange(1501, 2001)),
}
DOCUMENTS = {}


def request_of(scenario, index, customer_override=None):
    """Request number `index` of a scenario: the same for every variant."""
    if scenario not in DOCUMENTS:
        DOCUMENTS[scenario] = json.load(open(os.path.join(QUERIES, scenario + '.json')))
    document = DOCUMENTS[scenario]
    variables, customer = SCENARIOS[scenario](random.Random(f'{scenario}/{index}'))
    if customer_override is not None:
        customer = customer_override
    headers = {'Content-Type': 'application/json'}
    if customer is not None:
        headers['X-Customer-Id'] = str(customer)
    return json.dumps({'query': document['query'], 'operationName': document['operationName'], 'variables': variables}).encode(), headers


class Probe:
    """Sequential keep-alive client of one variant."""

    def __init__(self, variant):
        self.variant = variant
        self.conn = http.client.HTTPConnection('127.0.0.1', PORTS[variant], timeout=30)

    def send(self, scenario, index, sink=None, customer=None):
        body, headers = request_of(scenario, index, customer)
        self.conn.request('POST', '/graphql/', body=body, headers=headers)
        r = self.conn.getresponse()
        data = r.read()
        if r.status != 200 or b'"errors"' in data:
            raise SystemExit(f'{scenario}#{index}@{self.variant}: HTTP {r.status} {data[:400]!r}')
        if sink is not None:
            sink['time_us'].append(int(r.getheader('X-Bench-Time-Us')))
            sink['cpu_us'].append(int(r.getheader('X-Bench-Cpu-Us')))
            sink['mem'].append(int(r.getheader('X-Bench-Peak-Mem')))
            sink['io_us'].append(int(r.getheader('X-Bench-Io-Us') or 0))
            sink['io_calls'].append(int(r.getheader('X-Bench-Io-Calls') or 0))
            sink['resp_bytes'].append(len(data))
        return data


def compose(env, *args):
    proc = subprocess.run(['docker', 'compose', '--profile', 'shop', *args], cwd=ROOT, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(proc.stdout + proc.stderr)
    return proc.stdout


def sql(env, statement):
    proc = subprocess.run(['docker', 'compose', '--profile', 'shop', 'exec', '-T', 'mariadb', 'mariadb', '-h', '127.0.0.1', '-ushop', '-pshop', 'shop', '-N', '-e', statement],
                          cwd=ROOT, env=env, capture_output=True, text=True)
    return proc.stdout.strip() if proc.returncode == 0 else None


def wait_database(env, timeout=180):
    """The seed is complete when the last table of docker/mariadb/init.sql is filled and the server accepts TCP connections."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if sql(env, 'SELECT COUNT(*) FROM order_item') == '60000':
            return
        time.sleep(1)
    raise SystemExit('MariaDB is not ready')


def equivalence(probes, n):
    """Same request to every variant, bodies compared. Runs first: nothing has been written yet.

    cart-add answers with the cart, which the same request of the previous variant would have filled:
    there every variant and request gets a customer of its own, whose cart is still empty.
    """
    result = {}
    for scenario in SCENARIOS:
        different = 0
        for i in range(n):
            digests = set()
            for k, p in enumerate(probes.values()):
                customer = 1001 + (i * len(probes) + k) % 500 if scenario == 'cart-add' else None
                digests.add(hashlib.md5(p.send(scenario, i, customer=customer)).hexdigest())
            different += len(digests) > 1
        result[scenario] = {'requests': n, 'different': different}
    return result


def metrics(probes, scenario, first, n, sinks, warm, chunk=20):
    for p in probes.values():
        for i in range(warm):
            p.send(scenario, first + i)
    order = list(probes)
    for start in range(0, n, chunk):
        for v in (order if (start // chunk) % 2 == 0 else order[::-1]):
            for i in range(start, min(n, start + chunk)):
                probes[v].send(scenario, first + warm + i, sinks[v])


def mix(variant, duration, conns, threads):
    env = dict(os.environ, SHOP_QUERIES=QUERIES)
    out = subprocess.run(['wrk', f'-t{threads}', f'-c{conns}', f'-d{duration}s', '--latency', '-s', os.path.join(HERE, 'shop-mix.lua'),
                          f'http://127.0.0.1:{PORTS[variant]}'], env=env, capture_output=True, text=True).stdout

    def latency(label):
        m = re.search(rf'^\s*{label}\s+([\d.]+)(us|ms|s)\s*$', out, re.M)
        return float(m.group(1)) * {'us': 0.001, 'ms': 1, 's': 1000}[m.group(2)] if m else float('nan')

    rps = re.search(r'Requests/sec:\s+([\d.]+)', out)
    counted = re.search(r'GraphQL responses: (\d+), with errors: (\d+)', out)
    if not rps or not counted:
        raise SystemExit('wrk failed: ' + out)
    bad = re.search(r'Non-2xx or 3xx responses: (\d+)', out)
    return {'rps': float(rps.group(1)), 'p50_ms': latency('50%'), 'p90_ms': latency('90%'), 'p99_ms': latency('99%'),
            'responses': int(counted.group(1)), 'errors': int(counted.group(2)) + (int(bad.group(1)) if bad else 0),
            'socket_errors': 'Socket errors' in out}


def med(values):
    return st.median(values)


def run_config(config, args, variants):
    env = dict(os.environ, BENCH_SCHEMA='shop', BENCH_FILLER_TYPES=str(args.filler_types), BENCH_FPM_CHILDREN=str(args.workers),
               SHOP_DB_PERSISTENT=str(int(args.persistent)), **CONFIGS[config])
    # everything is recreated: an empty cache and the seeded database for every configuration
    # (--renew-anon-volumes: a recreated MariaDB would otherwise keep the data directory of the previous one)
    compose(env, 'up', '-d', '--force-recreate', '--renew-anon-volumes')
    wait_ready([PORTS[v] for v in variants])
    wait_database(env)
    print(f'== {config}: stack is up', flush=True)

    probes = {v: Probe(v) for v in variants}
    same = equivalence(probes, args.equivalence)
    print('   equivalence: ' + ', '.join(f"{s} {r['different']}/{r['requests']} different" for s, r in same.items()), flush=True)

    keys = ('time_us', 'cpu_us', 'mem', 'io_us', 'io_calls', 'resp_bytes')
    raw = {s: {v: {k: [] for k in keys} for v in variants} for s in SCENARIOS}
    load = {v: [] for v in variants}
    for rnd in range(args.rounds):
        for scenario in SCENARIOS:
            # the first round also brings every FPM worker (and the JIT) up to speed
            metrics(probes, scenario, 100000 * (rnd + 1), args.requests, raw[scenario], warm=(12 if rnd == 0 else 2) * args.workers)
            print(f'   round {rnd + 1} {scenario:9s}' + ''.join(
                f' | {v}: cpu={med(raw[scenario][v]["cpu_us"]) / 1000:5.2f}ms io={med(raw[scenario][v]["io_us"]) / 1000:5.2f}ms' for v in variants), flush=True)
        if args.duration:
            for v in (variants if rnd % 2 == 0 else variants[::-1]):
                load[v].append(mix(v, args.duration, args.conns, args.threads))
            print(f'   round {rnd + 1} mix      ' + ''.join(f' | {v}: {load[v][-1]["rps"]:6.0f} req/s p99={load[v][-1]["p99_ms"]:5.1f}ms' for v in variants), flush=True)
    for p in probes.values():
        p.conn.close()

    result = {'scenarios': {}, 'mix': {}, 'equivalence': same, 'orders_placed': int(sql(env, 'SELECT COUNT(*) FROM orders') or 20000) - 20000}
    for scenario in SCENARIOS:
        result['scenarios'][scenario] = {}
        for v in variants:
            r = raw[scenario][v]
            result['scenarios'][scenario][v] = {
                'wall_ms_p50': med(r['time_us']) / 1000,
                'wall_ms_p90': st.quantiles(r['time_us'], n=10)[8] / 1000,
                'cpu_ms_p50': med(r['cpu_us']) / 1000,
                'io_ms_p50': med(r['io_us']) / 1000,
                'io_calls': med(r['io_calls']),
                'peak_mem_kib': med(r['mem']) / 1024,
                'resp_bytes': med(r['resp_bytes']),
                'requests': len(r['cpu_us']),
            }
    for v in variants:
        if load[v]:
            result['mix'][v] = {
                'rps': med([x['rps'] for x in load[v]]),
                'rps_all': [x['rps'] for x in load[v]],
                'p50_ms': med([x['p50_ms'] for x in load[v]]),
                'p90_ms': med([x['p90_ms'] for x in load[v]]),
                'p99_ms': med([x['p99_ms'] for x in load[v]]),
                'responses': sum(x['responses'] for x in load[v]),
                'errors': sum(x['errors'] for x in load[v]),
                'socket_errors': any(x['socket_errors'] for x in load[v]),
            }
    return result


def pct(ref, cur):
    if not ref:
        return ''
    v = (cur / ref - 1) * 100
    return ' (±0 %)' if abs(v) < 0.5 else f' ({v:+.0f} %)'


def markdown(results, args, variants):
    base = variants[0]
    out = [f'Shop scenarios: {args.workers} FPM workers per variant, {args.requests} x {args.rounds} sequential requests per scenario and variant, '
           f'mix: `wrk -t{args.threads} -c{args.conns} -d{args.duration}s`, {args.rounds} rounds, median.', '']
    for config, r in results.items():
        out += [f'## {CONFIG_LABEL[config]}', '',
                '| scenario | variant | CPU p50 | wall p50 | waiting for MariaDB + Memcached | round trips | peak heap | response |',
                '|---|---|--:|--:|--:|--:|--:|--:|']
        for scenario, per in r['scenarios'].items():
            b = per[base]
            for v in variants:
                x = per[v]
                d = (lambda key: '') if v == base else (lambda key: pct(b[key], x[key]))
                out.append(f"| `{scenario}` | {VARIANT_LABEL.get(v, v)} | {x['cpu_ms_p50']:.2f} ms{d('cpu_ms_p50')} | {x['wall_ms_p50']:.2f} ms{d('wall_ms_p50')} | "
                           f"{x['io_ms_p50']:.2f} ms | {x['io_calls']:.0f} | {x['peak_mem_kib']:.0f} KiB{d('peak_mem_kib')} | {x['resp_bytes'] / 1024:.1f} KiB |")
        different = {s: e for s, e in r['equivalence'].items() if e['different']}
        out += ['', 'Responses of the variants: ' + ('identical for every scenario' if not different else 'DIFFERENT for ' + ', '.join(
            f"{s} ({e['different']} of {e['requests']})" for s, e in different.items()))
            + f" ({next(iter(r['equivalence'].values()))['requests']} requests per scenario, before anything was written).", '']
        if r['mix']:
            out += ['Traffic mix (30 % listing, 25 % product, 15 % home, 10 % search, 10 % account, 5 % cart-add, 5 % checkout):', '',
                    '| variant | requests/s | latency p50 | p90 | p99 | failed requests |', '|---|--:|--:|--:|--:|--:|']
            b = r['mix'][base]
            for v in variants:
                x = r['mix'][v]
                d = (lambda key: '') if v == base else (lambda key: pct(b[key], x[key]))
                out.append(f"| {VARIANT_LABEL.get(v, v)} | {x['rps']:.0f}{d('rps')} | {x['p50_ms']:.1f} ms{d('p50_ms')} | {x['p90_ms']:.1f} ms | {x['p99_ms']:.1f} ms{d('p99_ms')} | "
                           f"{x['errors']} of {x['responses']} |")
            out += ['', f"{r['orders_placed']} orders were placed during this run.", '']
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--configs', default='opcache,preload-jit', help='runtime configurations, see scripts/matrix.py')
    ap.add_argument('--variants', default='baseline,optimized,cached', help='the first one is the reference of the deltas')
    ap.add_argument('--workers', type=int, default=8, help='FPM workers per variant')
    ap.add_argument('--filler-types', type=int, default=300)
    ap.add_argument('--persistent', action='store_true', help='persistent database connections (PDO::ATTR_PERSISTENT)')
    ap.add_argument('--equivalence', type=int, default=25, help='requests per scenario of the equivalence pass')
    ap.add_argument('--rounds', type=int, default=3)
    ap.add_argument('--requests', type=int, default=200, help='sequential requests per scenario, variant and round')
    ap.add_argument('--duration', type=int, default=20, help='seconds per wrk pass (0 = skip)')
    ap.add_argument('--conns', type=int, default=16)
    ap.add_argument('--threads', type=int, default=2)
    ap.add_argument('--keep', action='store_true', help='leave MariaDB and Memcached running')
    ap.add_argument('--out', default='', help='path prefix for .md and .json')
    args = ap.parse_args()

    variants = args.variants.split(',')
    results = {}
    try:
        for config in args.configs.split(','):
            results[config] = run_config(config, args, variants)
            if args.out:
                # after every configuration: a later one that fails does not cost the earlier ones
                open(args.out + '.md', 'w').write(markdown(results, args, variants) + '\n')
                json.dump({'args': vars(args), 'results': results}, open(args.out + '.json', 'w'), indent=1)
    finally:
        if not args.keep:
            subprocess.run(['docker', 'compose', '--profile', 'shop', 'rm', '-sfv', 'mariadb', 'memcached'], cwd=ROOT, capture_output=True)

    text = markdown(results, args, variants)
    print('\n' + text)
    if args.out:
        open(args.out + '.md', 'w').write(text + '\n')
        json.dump({'args': vars(args), 'results': results}, open(args.out + '.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
