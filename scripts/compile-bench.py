#!/usr/bin/env python3
"""Container compile benchmark: cold cache:warmup of the attribute schema, per bundle variant.

Each (variant, entities, env) combination runs in a throw-away container of the benchmark image,
with the variant's bundle source mounted, so the FPM stack is not touched.

  scripts/compile-bench.py --entities 100,300,1000 --envs prod,dev --rounds 5 --out results/compile
  scripts/compile-bench.py --entities 1000 --variants optimized --profile   # + excimer profile
  scripts/compile-bench.py --variants baseline,step3=/path/to/bundle/src    # any source directory
  scripts/compile-bench.py --variants baseline,optimized,old=bundle/optimized/src \
      --variant-env old=BENCH_TYPES_AS_SERVICES=1,BENCH_EXPOSE_TYPES_CONFIG=1   # options of commits 8 and 10

The first variant is the reference of the deltas. "baseline" and "optimized" default to
bundle/<name>/src (BASELINE_SRC / OPTIMIZED_SRC from the environment or .env override that).
--php-ini adds settings to the measured PHP process, e.g. opcache.enable_cli=1.
--rebuild measures what a developer waits for: cache:warmup after editing one attribute class.
--command replaces cache:warmup, e.g. "about": in dev the next command or request rebuilds the
container and runs the mandatory cache warmers once, cache:warmup runs them a second time.
--var-dir puts var/ of the app on a host directory (one sub directory per variant), e.g. on a
slower file system.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def dotenv():
    values = {}
    path = os.path.join(ROOT, '.env')
    if os.path.exists(path):
        for line in open(path):
            if '=' in line and not line.lstrip().startswith('#'):
                key, value = line.split('=', 1)
                values[key.strip()] = value.strip()
    return values


def source_of(variant):
    """"name=/path/to/src", or a name resolved through <NAME>_SRC and bundle/<name>/src."""
    if '=' in variant:
        name, src = variant.split('=', 1)
    else:
        name = variant
        key = name.upper() + '_SRC'
        src = os.environ.get(key) or dotenv().get(key) or os.path.join('bundle', name, 'src')
    src = os.path.normpath(os.path.join(ROOT, src))
    if not os.path.isdir(src):
        raise SystemExit(f'{name}: no bundle source in {src} (run scripts/setup-bundle.sh or pass {name}=/path/to/src)')
    return name, src


def run(variant, src, entities, env, rounds, profile_dir, php_ini='', rebuild=False, extra_env=(), command='cache:warmup', var_dir=None):
    profile = ''
    mounts = ['-v', f'{src}:/srv/bundle/src:ro', '-v', f'{ROOT}/app/bin:/srv/app/bin:ro', '-v', f'{ROOT}/app/config:/srv/app/config:ro']
    if var_dir:
        host_var = os.path.join(var_dir, variant)
        os.makedirs(host_var, exist_ok=True)
        mounts += ['-v', f'{host_var}:/srv/app/var']
    if profile_dir:
        os.makedirs(profile_dir, exist_ok=True)
        mounts += ['-v', f'{profile_dir}:/out']
        profile = f'/out/compile-{variant}-{entities}-{env}.folded'
    script = (
        'cd /srv/app && rm -rf src/GraphQL/Filler src/GraphQL/Attr var/cache && '
        f'php bin/generate-attributes.php {entities} && '
        'composer dump-autoload --no-dev --classmap-authoritative --quiet && '
        f'php bin/compile-bench.php {env} {rounds} {profile}'
    )
    cmd = ['docker', 'run', '--rm', '--network', 'host', '-e', 'BENCH_SCHEMA=attribute', '-e', f'BENCH_COMPILE_INI={php_ini}', '-e', f'BENCH_COMPILE_REBUILD={int(rebuild)}', '-e', f'BENCH_COMPILE_COMMAND={command}',
           *[x for kv in extra_env for x in ('-e', kv)], *mounts,
           '--entrypoint', 'sh', 'gqlbundle-bench', '-c', script]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout + proc.stderr)
        raise SystemExit(f'{variant} / {entities} / {env} failed')
    return json.loads(proc.stdout.strip().splitlines()[-1])


def mib(b):
    return f'{b / 1048576:.1f}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--entities', default='100,300,1000')
    ap.add_argument('--envs', default='prod,dev')
    ap.add_argument('--variants', default='baseline,optimized', help='name or name=/path/to/bundle/src, the first one is the reference')
    ap.add_argument('--php-ini', default='', help='extra ini settings of the measured process, e.g. "opcache.enable_cli=1,opcache.jit=tracing"')
    ap.add_argument('--rounds', type=int, default=5)
    ap.add_argument('--profile', action='store_true', help='record an excimer profile of one extra round')
    ap.add_argument('--rebuild', action='store_true', help='measure cache:warmup after editing one attribute class, on an existing cache (use with --envs dev)')
    ap.add_argument('--command', default='cache:warmup', help='console command of each round, e.g. "about" (see above)')
    ap.add_argument('--var-dir', help='host directory for var/ of the app, one sub directory per variant')
    ap.add_argument('--variant-env', action='append', default=[],
                    help='NAME=KEY=VALUE[,KEY=VALUE]: environment of one variant, e.g. the switches of config/packages/graphql_bc_options.php')
    ap.add_argument('--out', help='path prefix for .md and .json')
    args = ap.parse_args()
    extra = {}
    for spec in args.variant_env:
        name, pairs = spec.split('=', 1)
        extra[name] = pairs.split(',')

    variants = [source_of(v) for v in args.variants.split(',')]
    reference = variants[0][0]
    results = []
    for entities in [int(x) for x in args.entities.split(',')]:
        for env in args.envs.split(','):
            for variant, src in variants:
                r = run(variant, src, entities, env, args.rounds, os.path.join(ROOT, 'results') if args.profile else None, args.php_ini, args.rebuild,
                        extra.get(variant, ()), args.command, args.var_dir)
                r.update(variant=variant, entities=entities)
                results.append(r)
                m, a = r['median'], r['artifacts']
                print(f"{entities:>5} {env:<4} {variant:<12} wall {m['wall_ms']:8.0f} ms  cpu {m['cpu_ms']:8.0f} ms  "
                      f"heap {mib(m['heap_peak']):>7} MiB  rss {mib(m['rss_peak']):>7} MiB  "
                      f"container {mib(a['container_php']['bytes']):>6} MiB  types {mib(a['type_definitions']['bytes']):>6} MiB  "
                      f"schema {r['definitions_hash'][:8]}", flush=True)

    lines = ['| entities | classes | env | variant | wall | CPU | peak heap | peak RSS | container PHP | type definitions |',
             '|---:|---:|---|---|---:|---:|---:|---:|---:|---:|']
    base = {}
    for r in results:
        m, a = r['median'], r['artifacts']
        key = (r['entities'], r['env'])
        if r['variant'] == reference:
            base[key] = m

        def cell(name, fmt, scale=1.0, unit=''):
            text = fmt.format(m[name] / scale) + unit
            if r['variant'] != reference and key in base and base[key][name]:
                text += f" ({(m[name] / base[key][name] - 1) * 100:+.0f} %)"
            return text
        lines.append(f"| {r['entities']} | {4 * r['entities'] + 2} | {r['env']} | {r['variant']} | "
                     f"{cell('wall_ms', '{:.2f}', 1000, ' s')} | {cell('cpu_ms', '{:.2f}', 1000, ' s')} | "
                     f"{cell('heap_peak', '{:.1f}', 1048576, ' MiB')} | {cell('rss_peak', '{:.1f}', 1048576, ' MiB')} | "
                     f"{mib(a['container_php']['bytes'])} MiB | {mib(a['type_definitions']['bytes'])} MiB |")
    table = '\n'.join(lines)
    for key in sorted({(r['entities'], r['env']) for r in results}):
        hashes = {r['definitions_hash'] for r in results if (r['entities'], r['env']) == key}
        if len(hashes) > 1:
            table += f'\n\nWARNING: generated types differ between variants for {key}'
    print('\n' + table)
    if args.out:
        open(args.out + '.md', 'w').write(table + '\n')
        json.dump(results, open(args.out + '.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
