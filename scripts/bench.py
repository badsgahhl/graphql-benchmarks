#!/usr/bin/env python3
"""A/B benchmark of bundle variants behind nginx + PHP-FPM.

Two passes per scenario and variant, interleaved over several rounds:
  1. metrics pass  - sequential keep-alive requests; reads in-process wall time, CPU time and
                     peak heap from X-Bench-* response headers (low noise, no queueing).
  2. load pass     - wrk; throughput and latency percentiles under concurrency.
"""
import argparse, http.client, json, os, re, statistics as st, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCENARIOS = {
    'noop':     ('GET',  '/noop', None),
    'ping':     ('POST', '/graphql/', 'ping'),
    'product':  ('POST', '/graphql/', 'product'),
    'list':     ('POST', '/graphql/', 'list'),
    'mutation': ('POST', '/graphql/', 'mutation'),
    # BENCH_SCHEMA=attribute
    'attr-entity':   ('POST', '/graphql/', 'attr-entity'),
    'attr-list':     ('POST', '/graphql/', 'attr-list'),
    'attr-mutation': ('POST', '/graphql/', 'attr-mutation'),
}


def body_of(name):
    return open(os.path.join(ROOT, 'queries', name + '.json'), 'rb').read() if name else None


class Probe:
    """Sequential keep-alive client reading the X-Bench-* headers."""

    def __init__(self, port, scenario):
        self.method, self.path, bodyname = SCENARIOS[scenario]
        self.body = body_of(bodyname)
        self.headers = {'Content-Type': 'application/json'} if self.body else {}
        self.conn = http.client.HTTPConnection('127.0.0.1', port, timeout=30)
        self.tag = f'{scenario}@{port}'
        self.resp_bytes = 0

    def run(self, n, sink=None):
        for _ in range(n):
            self.conn.request(self.method, self.path, body=self.body, headers=self.headers)
            r = self.conn.getresponse()
            data = r.read()
            if r.status != 200 or b'"errors"' in data:
                raise SystemExit(f'{self.tag}: HTTP {r.status} {data[:300]!r}')
            if sink is not None:
                sink['time_us'].append(int(r.getheader('X-Bench-Time-Us')))
                sink['cpu_us'].append(int(r.getheader('X-Bench-Cpu-Us')))
                sink['mem'].append(int(r.getheader('X-Bench-Peak-Mem')))
                self.resp_bytes = len(data)


def metrics_pass(variants, scenario, n, sinks, chunk=20, warm=40):
    """Interleaves the variants in small chunks so machine noise hits all of them equally."""
    probes = {v: Probe(port, scenario) for v, port in variants}
    for p in probes.values():
        p.run(warm)
    done = 0
    while done < n:
        for v, _ in (variants if (done // chunk) % 2 == 0 else variants[::-1]):
            probes[v].run(chunk, sinks[v])
        done += chunk
    for v, p in probes.items():
        sinks[v]['resp_bytes'] = p.resp_bytes
        p.conn.close()


def wrk_pass(port, scenario, duration, conns, threads):
    method, path, bodyname = SCENARIOS[scenario]
    cmd = ['wrk', f'-t{threads}', f'-c{conns}', f'-d{duration}s', '--latency']
    env = dict(os.environ)
    if bodyname:
        env['BENCH_BODY'] = os.path.join(ROOT, 'queries', bodyname + '.json')
        cmd += ['-s', os.path.join(HERE, 'post.lua')]
    cmd.append(f'http://127.0.0.1:{port}{path}')
    out = subprocess.run(cmd, env=env, capture_output=True, text=True).stdout

    def lat(label):
        mm = re.search(rf'^\s*{label}\s+([\d.]+)(us|ms|s)\s*$', out, re.M)
        return float(mm.group(1)) * {'us': 0.001, 'ms': 1, 's': 1000}[mm.group(2)] if mm else float('nan')

    rps = float(re.search(r'Requests/sec:\s+([\d.]+)', out).group(1))
    bad = re.search(r'Non-2xx or 3xx responses: (\d+)', out)
    if bad or 'Socket errors' in out:
        print('WARNING wrk errors:', out, file=sys.stderr)
    return {'rps': rps, 'p50_ms': lat('50%'), 'p99_ms': lat('99%')}


def med(x):
    return st.median(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variants', default='baseline=8081,optimized=8082')
    ap.add_argument('--scenarios', default='noop,ping,product,list,mutation')
    ap.add_argument('--rounds', type=int, default=3)
    ap.add_argument('--requests', type=int, default=300, help='sequential requests per metrics pass')
    ap.add_argument('--duration', type=int, default=10, help='seconds per wrk pass (0 = skip)')
    ap.add_argument('--conns', type=int, default=8)
    ap.add_argument('--threads', type=int, default=2)
    ap.add_argument('--label', default='')
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    variants = [(v.split('=')[0], int(v.split('=')[1])) for v in a.variants.split(',')]
    scenarios = a.scenarios.split(',')
    res = {s: {v: {'time_us': [], 'cpu_us': [], 'mem': [], 'rps': [], 'p50_ms': [], 'p99_ms': []} for v, _ in variants} for s in scenarios}

    for rnd in range(a.rounds):
        for s in scenarios:
            metrics_pass(variants, s, a.requests, res[s])
            line = f'round {rnd + 1} {s:13s}'
            for v, port in (variants if rnd % 2 == 0 else variants[::-1]):
                if a.duration:
                    w = wrk_pass(port, s, a.duration, a.conns, a.threads)
                    for k in w:
                        res[s][v][k].append(w[k])
            for v, _ in variants:
                r = res[s][v]
                line += f' | {v}: cpu={med(r["cpu_us"]):6.0f}us mem={med(r["mem"]) / 1024:6.0f}KiB' + (f' rps={r["rps"][-1]:6.0f}' if a.duration else '')
            print(line, flush=True)

    summary = {}
    for s in scenarios:
        summary[s] = {}
        for v, _ in variants:
            r = res[s][v]
            summary[s][v] = {
                'wall_ms_p50': med(r['time_us']) / 1000,
                'wall_ms_p90': st.quantiles(r['time_us'], n=10)[8] / 1000,
                'cpu_ms_p50': med(r['cpu_us']) / 1000,
                'cpu_ms_p10': st.quantiles(r['cpu_us'], n=10)[0] / 1000,
                'peak_mem_kib': med(r['mem']) / 1024,
                'resp_bytes': r['resp_bytes'],
                'rps': med(r['rps']) if r['rps'] else None,
                'rps_all': r['rps'],
                'lat_p50_ms': med(r['p50_ms']) if r['p50_ms'] else None,
                'lat_p99_ms': med(r['p99_ms']) if r['p99_ms'] else None,
            }

    base = variants[0][0]
    print(f'\n### {a.label}\n')
    print('| Scenario | Variant | wall p50 (ms) | CPU p50 (ms) | peak heap (KiB) | req/s | lat p50 (ms) | lat p99 (ms) |')
    print('|---|---|--:|--:|--:|--:|--:|--:|')

    def delta(cur, ref, v):
        return '' if v == base or not ref or cur is None else f' ({(cur / ref - 1) * 100:+.1f}%)'

    for s in scenarios:
        b = summary[s][base]
        for v, _ in variants:
            x = summary[s][v]
            rps = f'{x["rps"]:.0f}{delta(x["rps"], b["rps"], v)}' if x['rps'] else '-'
            print(f'| {s} | {v} | {x["wall_ms_p50"]:.2f}{delta(x["wall_ms_p50"], b["wall_ms_p50"], v)} '
                  f'| {x["cpu_ms_p50"]:.2f}{delta(x["cpu_ms_p50"], b["cpu_ms_p50"], v)} '
                  f'| {x["peak_mem_kib"]:.0f}{delta(x["peak_mem_kib"], b["peak_mem_kib"], v)} '
                  f'| {rps} | {x["lat_p50_ms"] or float("nan"):.2f} | {x["lat_p99_ms"] or float("nan"):.2f} |')
    if a.out:
        json.dump({'label': a.label, 'args': vars(a), 'summary': summary}, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
