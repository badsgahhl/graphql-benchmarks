#!/usr/bin/env python3
"""Differential check over the bundle's own functional test applications.

Boots every test case of the bundle (tests/Functional/App/config/*) with the baseline and with
the candidate source, on an empty cache, and compares: whether it boots (and the error if not),
the generated type classes, the SDL and the introspection result of every schema, and what the
type, query and mutation resolvers expose (aliases, solutions, options).

  scripts/testcases-diff.py --dev /path/to/checkout-with-vendor --baseline bundle/baseline --candidate bundle/optimized

Needs PHP on the host and a checkout of the bundle with its dev dependencies installed (--dev);
only its vendor/ directory is used. Differences listed under --expect are reported but do not fail.
"""
import argparse, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def snapshot(dev, bundle, name, tmp):
    out = os.path.join(tmp, name + '.json')
    env = dict(os.environ, TMPDIR=os.path.join(tmp, name))
    os.makedirs(env['TMPDIR'], exist_ok=True)
    subprocess.run(['php', '-d', 'memory_limit=-1', os.path.join(HERE, 'testcases-snapshot.php'), dev, bundle, out], check=True, env=env)
    return json.load(open(out))


def diff(a, b, path, found):
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(set(a) | set(b)):
            if key not in a:
                found.append((f'{path}/{key}', 'only in candidate', b[key]))
            elif key not in b:
                found.append((f'{path}/{key}', 'only in baseline', a[key]))
            else:
                diff(a[key], b[key], f'{path}/{key}', found)
    elif isinstance(a, list) and isinstance(b, list) and all(isinstance(x, str) for x in a + b):
        only_a, only_b = sorted(set(a) - set(b)), sorted(set(b) - set(a))
        if only_a or only_b:
            found.append((path, 'list differs', {'only in baseline': only_a, 'only in candidate': only_b}))
        elif a != b:
            found.append((path, 'same items, different order', None))
    elif a != b:
        found.append((path, 'differs', {'baseline': a, 'candidate': b}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dev', required=True, help='checkout of the bundle with vendor/ (dev dependencies)')
    ap.add_argument('--baseline', required=True)
    ap.add_argument('--candidate', required=True)
    ap.add_argument('--expect', default='', help='comma separated substrings of paths whose differences are intended')
    ap.add_argument('--out', default='')
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        base = snapshot(args.dev, args.baseline, 'baseline', tmp)
        cand = snapshot(args.dev, args.candidate, 'candidate', tmp)

    expected = [e for e in args.expect.split(',') if e]
    common = sorted(set(base) & set(cand))
    lines = [f'{len(common)} test cases compared (baseline only: {sorted(set(base) - set(cand)) or "-"}, candidate only: {sorted(set(cand) - set(base)) or "-"}).', '']
    unexpected = 0
    for case in common:
        found = []
        diff(base[case], cand[case], case, found)
        for path, kind, detail in found:
            intended = any(e in path for e in expected)
            unexpected += not intended
            text = json.dumps(detail, ensure_ascii=False)
            lines.append(f"- {'expected' if intended else 'UNEXPECTED'}: `{path}` {kind}" + (f': {text[:600]}' if detail is not None else ''))
    booted = sum(1 for c in common if base[c].get('boot') == 'ok')
    lines += ['', f'{booted} of {len(common)} test cases boot (the others are expected to fail, with the same error on both sides unless listed above).',
              f'{unexpected} unexpected difference(s).']
    report = '\n'.join(lines)
    print(report)
    if args.out:
        open(args.out, 'w').write(report + '\n')
    sys.exit(1 if unexpected else 0)


if __name__ == '__main__':
    main()
