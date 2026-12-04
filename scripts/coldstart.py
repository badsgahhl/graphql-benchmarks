#!/usr/bin/env python3
"""Cold starts: what the first requests cost, per bundle variant.

Two kinds of "cold" are measured, each on freshly created FPM containers:

  cold-container  var/cache is empty (BENCH_WARMUP=0): the first request builds the Symfony
                  container and generates the types, as on a deployment without cache:warmup.
  cold-requests   the cache was warmed (cache:warmup) but PHP-FPM just started: OPcache, the
                  realpath cache and APCu are empty.

Per run: the first request, the first request of the other workers (requests 2-8), and the warm
median afterwards. Time and peak heap are measured in-process (X-Bench-* headers), the wall time
of the very first request also from the client.

OPcache does not store a file that is younger than opcache.file_update_protection (2 s by default):
it is compiled again by every request until then. The script therefore waits (--settle) before the
first request, so that the files of cache:warmup are old enough, and again before the warm phase.
With an empty var/cache, requests 2-8 follow the first request at once: they fall into those 2 s
after the build, as the first requests of such a deployment do.

  scripts/coldstart.py --schema attribute --entities 1000 --out results/coldstart-attribute
  scripts/coldstart.py --schema yaml --preload --out results/coldstart-yaml-preload
"""
import argparse, http.client, json, os, statistics as st, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PORTS = {'baseline': 8081, 'optimized': 8082, 'cached': 8083}


def wait_fpm(services, env, timeout=900):
    """Waits for FPM to listen without sending a request (that would warm it up)."""
    deadline = time.time() + timeout
    pending = set(services)
    while pending and time.time() < deadline:
        for service in list(pending):
            logs = subprocess.run(['docker', 'compose', 'logs', '--no-log-prefix', service], cwd=ROOT, env=env, capture_output=True, text=True)
            if 'ready to handle connections' in logs.stdout + logs.stderr:
                pending.discard(service)
        if pending:
            time.sleep(1)
    if pending:
        raise SystemExit(f'not ready: {sorted(pending)}')


def request(port, body):
    t0 = time.perf_counter()
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=300)
    conn.request('POST', '/graphql/', body=body, headers={'Content-Type': 'application/json', 'Connection': 'close'})
    r = conn.getresponse()
    data = r.read()
    conn.close()
    if r.status != 200 or b'"errors"' in data:
        raise SystemExit(f'port {port}: HTTP {r.status} {data[:300]!r}')
    return {'client_ms': (time.perf_counter() - t0) * 1000, 'wall_ms': int(r.getheader('X-Bench-Time-Us')) / 1000,
            'cpu_ms': int(r.getheader('X-Bench-Cpu-Us')) / 1000, 'mem_kib': int(r.getheader('X-Bench-Peak-Mem')) / 1024}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variants', default='baseline,optimized,cached')
    ap.add_argument('--modes', default='cold-container,cold-requests')
    ap.add_argument('--schema', default='yaml', choices=['yaml', 'attribute'])
    ap.add_argument('--entities', type=int, default=1000)
    ap.add_argument('--filler-types', type=int, default=300)
    ap.add_argument('--scenario', default='', help='query of queries/ (default: product or attr-entity)')
    ap.add_argument('--preload', action='store_true')
    ap.add_argument('--jit', action='store_true')
    ap.add_argument('--runs', type=int, default=3, help='fresh containers per mode')
    ap.add_argument('--warm', type=int, default=200, help='requests of the warm phase')
    ap.add_argument('--settle', type=float, default=3.0, help='seconds to wait before the first request and before the warm phase (see above)')
    ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'coldstart'), help='path prefix of the result files')
    args = ap.parse_args()

    variants = args.variants.split(',')
    services = [f'fpm-{v}' for v in variants]
    scenario = args.scenario or ('attr-entity' if args.schema == 'attribute' else 'product')
    body = open(os.path.join(ROOT, 'queries', scenario + '.json'), 'rb').read()
    samples = {mode: {v: [] for v in variants} for mode in args.modes.split(',')}

    for mode in samples:
        for run in range(args.runs):
            env = dict(os.environ, BENCH_SCHEMA=args.schema, BENCH_ENTITIES=str(args.entities), BENCH_FILLER_TYPES=str(args.filler_types),
                       BENCH_WARMUP='0' if mode == 'cold-container' else '1', BENCH_PRELOAD='1' if args.preload else '0',
                       BENCH_JIT='1' if args.jit else '0', BENCH_OPCACHE='1')
            subprocess.run(['docker', 'compose', 'up', '-d', '--force-recreate', '--no-deps', *services], cwd=ROOT, env=env, check=True, capture_output=True)
            subprocess.run(['docker', 'compose', 'up', '-d', '--no-deps', 'nginx'], cwd=ROOT, env=env, check=True, capture_output=True)
            wait_fpm(services, env)
            time.sleep(args.settle)
            # one variant after the other: a cold start uses a full core, they must not compete
            for v in (variants if run % 2 == 0 else variants[::-1]):
                first = request(PORTS[v], body)
                others = [request(PORTS[v], body) for _ in range(7)]
                time.sleep(args.settle)
                warm = [request(PORTS[v], body) for _ in range(args.warm)][args.warm // 4:]
                samples[mode][v].append({
                    'first': first,
                    'next_max_wall_ms': max(x['wall_ms'] for x in others),
                    'next_max_mem_kib': max(x['mem_kib'] for x in others),
                    'warm_wall_ms': st.median(x['wall_ms'] for x in warm),
                    'warm_cpu_ms': st.median(x['cpu_ms'] for x in warm),
                    'warm_mem_kib': st.median(x['mem_kib'] for x in warm),
                })
            print(mode, 'run', run + 1, {v: round(samples[mode][v][-1]['first']['wall_ms'], 1) for v in variants}, flush=True)

    base = variants[0]
    summary = {}
    for mode, per_variant in samples.items():
        summary[mode] = {}
        for v, runs in per_variant.items():
            summary[mode][v] = {
                'first_wall_ms': st.median(r['first']['wall_ms'] for r in runs),
                'first_client_ms': st.median(r['first']['client_ms'] for r in runs),
                'first_cpu_ms': st.median(r['first']['cpu_ms'] for r in runs),
                'first_mem_kib': st.median(r['first']['mem_kib'] for r in runs),
                'next_max_wall_ms': st.median(r['next_max_wall_ms'] for r in runs),
                'next_max_mem_kib': st.median(r['next_max_mem_kib'] for r in runs),
                'warm_wall_ms': st.median(r['warm_wall_ms'] for r in runs),
                'warm_mem_kib': st.median(r['warm_mem_kib'] for r in runs),
            }

    def cell(mode, v, key, fmt, scale=1.0):
        x = summary[mode][v][key] / scale
        ref = summary[mode][base][key] / scale
        text = fmt.format(x)
        return text if v == base or not ref else f'{text} ({(x / ref - 1) * 100:+.0f} %)'

    lines = [f'Scenario `{scenario}`, schema {args.schema}, OPcache on' + (', preload' if args.preload else '') + (', JIT' if args.jit else '')
             + f', median of {args.runs} fresh containers.', '',
             '| mode | variant | first request: wall | CPU | peak heap | slowest of requests 2-8: wall | peak heap | warm: wall | peak heap |',
             '|---|---|--:|--:|--:|--:|--:|--:|--:|']
    for mode in summary:
        for v in variants:
            lines.append(f"| {mode} | {v} | {cell(mode, v, 'first_wall_ms', '{:.0f} ms')} | {cell(mode, v, 'first_cpu_ms', '{:.0f} ms')} | "
                         f"{cell(mode, v, 'first_mem_kib', '{:.1f} MiB', 1024)} | {cell(mode, v, 'next_max_wall_ms', '{:.1f} ms')} | "
                         f"{cell(mode, v, 'next_max_mem_kib', '{:.1f} MiB', 1024)} | {cell(mode, v, 'warm_wall_ms', '{:.2f} ms')} | "
                         f"{cell(mode, v, 'warm_mem_kib', '{:.2f} MiB', 1024)} |")
    table = '\n'.join(lines)
    print('\n' + table)
    open(args.out + '.md', 'w').write(table + '\n')
    json.dump({'args': vars(args), 'summary': summary, 'samples': samples}, open(args.out + '.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
