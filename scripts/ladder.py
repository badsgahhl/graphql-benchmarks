#!/usr/bin/env python3
"""Per-commit ladder: measures every commit of a range against its parent.

  scripts/ladder.py --repo bundle/optimized --range 19d06d30..HEAD --compile --runtime
  scripts/ladder.py --repo ../GraphQLBundle --range master..my-branch --runtime --schema attribute --entities 1000

The source of every step (the base and each commit that touches src/) is exported to
bundle/ladder/<nn>-<sha>/src.

  --compile  cold cache:warmup of the attribute schema for all steps (scripts/compile-bench.py)
  --runtime  A/B of each step against the previous one behind nginx + PHP-FPM (metrics pass of
             scripts/bench.py; fpm-baseline runs the parent, fpm-optimized the commit), plus the
             last step against the base. The responses of both sides are compared byte by byte.
"""
import argparse, hashlib, http.client, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
YAML_SCENARIOS = 'noop,ping,product,list,mutation'
ATTRIBUTE_SCENARIOS = 'noop,ping,attr-entity,attr-list,attr-mutation'


def git(repo, *args):
    return subprocess.run(['git', '-C', repo, *args], check=True, capture_output=True, text=True).stdout.strip()


def export_steps(repo, rev_range):
    base, head = rev_range.split('..')
    commits = [base] + git(repo, 'rev-list', '--reverse', f'{base}..{head}').split()
    steps = []
    for i, rev in enumerate(commits):
        sha = git(repo, 'rev-parse', '--short=8', rev)
        if i and not subprocess.run(['git', '-C', repo, 'diff', '--quiet', f'{rev}~1', rev, '--', 'src']).returncode:
            continue  # nothing to measure: the commit does not touch the source
        name = f'c{len(steps):02d}'
        target = os.path.join(ROOT, 'bundle', 'ladder', f'{name}-{sha}')
        if not os.path.isdir(os.path.join(target, 'src')):
            os.makedirs(target, exist_ok=True)
            archive = subprocess.Popen(['git', '-C', repo, 'archive', rev, 'src'], stdout=subprocess.PIPE)
            subprocess.run(['tar', '-x', '-C', target], stdin=archive.stdout, check=True)
            archive.wait()
        steps.append({'name': name, 'sha': sha, 'subject': git(repo, 'log', '-1', '--format=%s', rev) if i else 'base', 'src': os.path.join(target, 'src')})
    return steps


def wait_ready(ports, timeout=600):
    deadline = time.time() + timeout
    pending = set(ports)
    while pending and time.time() < deadline:
        for port in list(pending):
            try:
                conn = http.client.HTTPConnection('127.0.0.1', port, timeout=5)
                conn.request('GET', '/noop')
                if conn.getresponse().status == 200:
                    pending.discard(port)
                conn.close()
            except OSError:
                pass
        if pending:
            time.sleep(1)
    if pending:
        raise SystemExit(f'not ready after {timeout}s: {sorted(pending)}')


def body_hash(port, scenario):
    if scenario == 'noop':
        return None
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=30)
    body = open(os.path.join(ROOT, 'queries', scenario + '.json'), 'rb').read()
    conn.request('POST', '/graphql/', body=body, headers={'Content-Type': 'application/json'})
    data = conn.getresponse().read()
    conn.close()
    return hashlib.md5(data).hexdigest()


def runtime_pair(parent, child, args, scenarios, out):
    env = dict(os.environ, BASELINE_SRC=parent['src'], OPTIMIZED_SRC=child['src'], BENCH_SCHEMA=args.schema,
               BENCH_ENTITIES=str(args.entities), BENCH_FILLER_TYPES=str(args.filler_types))
    subprocess.run(['docker', 'compose', 'up', '-d', '--force-recreate', '--no-deps', 'fpm-baseline', 'fpm-optimized'],
                   cwd=ROOT, env=env, check=True, capture_output=True)
    subprocess.run(['docker', 'compose', 'up', '-d', '--no-deps', 'nginx'], cwd=ROOT, env=env, check=True, capture_output=True)
    wait_ready([8081, 8082])
    identical = all(body_hash(8081, s) == body_hash(8082, s) for s in scenarios.split(','))
    subprocess.run([sys.executable, os.path.join(HERE, 'bench.py'), '--variants', 'baseline=8081,optimized=8082',
                    '--scenarios', scenarios, '--rounds', str(args.rounds), '--requests', str(args.requests), '--duration', '0',
                    '--label', f"{parent['name']} -> {child['name']}", '--out', out], check=True, capture_output=True)
    summary = json.load(open(out))['summary']
    return {'parent': parent['name'], 'child': child['name'], 'identical_responses': identical, 'summary': summary}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, help='git checkout of the bundle')
    ap.add_argument('--range', required=True, help='base..head')
    ap.add_argument('--compile', action='store_true')
    ap.add_argument('--runtime', action='store_true')
    ap.add_argument('--schema', default='yaml', choices=['yaml', 'attribute'], help='schema of the runtime ladder')
    ap.add_argument('--entities', type=int, default=1000, help='entities of the attribute schema')
    ap.add_argument('--filler-types', type=int, default=300, help='filler types of the YAML schema')
    ap.add_argument('--rounds', type=int, default=3)
    ap.add_argument('--requests', type=int, default=300)
    ap.add_argument('--compile-rounds', type=int, default=5)
    ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'ladder'), help='path prefix of the result files')
    args = ap.parse_args()

    steps = export_steps(os.path.abspath(args.repo), args.range)
    for s in steps:
        print(f"{s['name']} {s['sha']} {s['subject']}", flush=True)
    json.dump(steps, open(args.out + '-steps.json', 'w'), indent=1)

    if args.compile:
        subprocess.run([sys.executable, os.path.join(HERE, 'compile-bench.py'), '--entities', str(args.entities), '--envs', 'prod',
                        '--rounds', str(args.compile_rounds), '--variants', ','.join(f"{s['name']}={s['src']}" for s in steps),
                        '--out', f'{args.out}-compile-{args.entities}'], check=True)

    if args.runtime:
        scenarios = ATTRIBUTE_SCENARIOS if args.schema == 'attribute' else YAML_SCENARIOS
        tag = f'{args.schema}-{args.entities if args.schema == "attribute" else args.filler_types}'
        pairs = [(steps[i - 1], steps[i]) for i in range(1, len(steps))]
        if len(steps) > 2:
            pairs.append((steps[0], steps[-1]))
        results = []
        for parent, child in pairs:
            r = runtime_pair(parent, child, args, scenarios, f"{args.out}-runtime-{tag}-{parent['name']}-{child['name']}.json")
            results.append(r)
            cells = []
            for s in scenarios.split(','):
                b, o = r['summary'][s]['baseline'], r['summary'][s]['optimized']
                cells.append(f"{s} cpu {b['cpu_ms_p50']:.2f}->{o['cpu_ms_p50']:.2f} ({(o['cpu_ms_p50'] / b['cpu_ms_p50'] - 1) * 100:+.1f}%) "
                             f"mem {b['peak_mem_kib']:.0f}->{o['peak_mem_kib']:.0f}")
            print(f"{r['parent']}->{r['child']} identical={r['identical_responses']} | " + ' | '.join(cells), flush=True)

        lines = [f'Runtime ladder, schema {tag}: CPU p50 in ms and peak heap in KiB per request, parent -> commit.', '',
                 '| step | ' + ' | '.join(f'{s} CPU | {s} heap' for s in scenarios.split(',')) + ' | same responses |',
                 '|---|' + '--:|' * (2 * len(scenarios.split(','))) + '---|']
        for r in results:
            row = f"| {r['parent']} -> {r['child']} |"
            for s in scenarios.split(','):
                b, o = r['summary'][s]['baseline'], r['summary'][s]['optimized']
                row += (f" {b['cpu_ms_p50']:.2f} -> {o['cpu_ms_p50']:.2f} ({(o['cpu_ms_p50'] / b['cpu_ms_p50'] - 1) * 100:+.0f} %) |"
                        f" {b['peak_mem_kib']:.0f} -> {o['peak_mem_kib']:.0f} ({(o['peak_mem_kib'] / b['peak_mem_kib'] - 1) * 100:+.0f} %) |")
            lines.append(row + f" {'yes' if r['identical_responses'] else 'NO'} |")
        table = '\n'.join(lines)
        print('\n' + table)
        open(f'{args.out}-runtime-{tag}.md', 'w').write(table + '\n')
        json.dump(results, open(f'{args.out}-runtime-{tag}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
