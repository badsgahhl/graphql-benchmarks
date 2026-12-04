#!/usr/bin/env python3
"""Runs the request benchmark under several PHP runtime configurations.

Answers "do the code changes still matter once OPcache, preloading and the JIT are on?":
every configuration restarts the FPM services with the matching settings and compares the
variants against each other inside that configuration.

  scripts/matrix.py --schema yaml --out results/matrix-yaml
  scripts/matrix.py --schema attribute --entities 1000 --configs opcache,preload,preload-jit --out results/matrix-attribute

Configurations:
  no-opcache   opcache.enable=0 (every request compiles every file it touches)
  opcache      OPcache, validate_timestamps=0 (default of the image)
  preload      + opcache.preload of the Symfony container
  jit          OPcache + tracing JIT
  preload-jit  + both
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from ladder import wait_ready, YAML_SCENARIOS, ATTRIBUTE_SCENARIOS  # noqa: E402

CONFIGS = {
    'no-opcache': {'BENCH_OPCACHE': '0', 'BENCH_PRELOAD': '0', 'BENCH_JIT': '0'},
    'opcache': {'BENCH_OPCACHE': '1', 'BENCH_PRELOAD': '0', 'BENCH_JIT': '0'},
    'preload': {'BENCH_OPCACHE': '1', 'BENCH_PRELOAD': '1', 'BENCH_JIT': '0'},
    'jit': {'BENCH_OPCACHE': '1', 'BENCH_PRELOAD': '0', 'BENCH_JIT': '1'},
    'preload-jit': {'BENCH_OPCACHE': '1', 'BENCH_PRELOAD': '1', 'BENCH_JIT': '1'},
}
PORTS = {'baseline': 8081, 'optimized': 8082, 'cached': 8083}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--configs', default='no-opcache,opcache,preload,jit,preload-jit')
    ap.add_argument('--variants', default='baseline,optimized,cached')
    ap.add_argument('--schema', default='yaml', choices=['yaml', 'attribute'])
    ap.add_argument('--entities', type=int, default=1000)
    ap.add_argument('--filler-types', type=int, default=300)
    ap.add_argument('--scenarios', default='')
    ap.add_argument('--rounds', type=int, default=3)
    ap.add_argument('--requests', type=int, default=300)
    ap.add_argument('--duration', type=int, default=5, help='seconds per wrk pass (0 = skip)')
    ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'matrix'), help='path prefix of the result files')
    args = ap.parse_args()

    variants = args.variants.split(',')
    scenarios = args.scenarios or (ATTRIBUTE_SCENARIOS if args.schema == 'attribute' else YAML_SCENARIOS)
    services = [f'fpm-{v}' for v in variants]
    results = {}

    for config in args.configs.split(','):
        env = dict(os.environ, BENCH_SCHEMA=args.schema, BENCH_ENTITIES=str(args.entities),
                   BENCH_FILLER_TYPES=str(args.filler_types), **CONFIGS[config])
        subprocess.run(['docker', 'compose', 'up', '-d', '--force-recreate', '--no-deps', *services], cwd=ROOT, env=env, check=True, capture_output=True)
        subprocess.run(['docker', 'compose', 'up', '-d', '--no-deps', 'nginx'], cwd=ROOT, env=env, check=True, capture_output=True)
        wait_ready([PORTS[v] for v in variants])
        out = f'{args.out}-{config}.json'
        # without OPcache a request takes 10 to 50 times longer: fewer of them say the same
        requests = args.requests if config != 'no-opcache' else max(40, args.requests // 5)
        subprocess.run([sys.executable, os.path.join(HERE, 'bench.py'), '--variants', ','.join(f'{v}={PORTS[v]}' for v in variants),
                        '--scenarios', scenarios, '--rounds', str(args.rounds), '--requests', str(requests),
                        '--duration', str(args.duration), '--label', config, '--out', out], check=True, capture_output=True)
        results[config] = json.load(open(out))['summary']
        os.remove(out)
        print(config, 'done', flush=True)

    base = variants[0]

    def cell(config, scenario, variant, key, fmt):
        x = results[config][scenario][variant][key]
        if x is None:
            return '-'
        text = fmt.format(x)
        ref = results[config][scenario][base][key]
        return text if variant == base or not ref else f'{text} ({(x / ref - 1) * 100:+.0f} %)'

    lines = []
    for title, key, fmt in (('CPU per request, p50 (ms)', 'cpu_ms_p50', '{:.2f}'), ('Peak heap per request (KiB)', 'peak_mem_kib', '{:.0f}'),
                            ('Throughput (req/s, wrk)', 'rps', '{:.0f}')):
        if key == 'rps' and not args.duration:
            continue
        lines += [f'### {title}', '', '| configuration | scenario | ' + ' | '.join(variants) + ' |', '|---|---|' + '--:|' * len(variants)]
        for config in results:
            for scenario in scenarios.split(','):
                lines.append(f'| {config} | {scenario} | ' + ' | '.join(cell(config, scenario, v, key, fmt) for v in variants) + ' |')
        lines.append('')
    table = '\n'.join(lines)
    print('\n' + table)
    open(args.out + '.md', 'w').write(table)
    json.dump({'args': vars(args), 'results': results}, open(args.out + '.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
