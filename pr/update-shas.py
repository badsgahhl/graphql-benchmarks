#!/usr/bin/env python3
"""Updates the commit ids of the bundle branch after its commits were rewritten (same subjects, same trees).

  pr/update-shas.py --repo /path/to/GraphQLBundle [--range 19d06d30..perf/fpm-high-throughput] [--dry-run]

Commits are matched by their subject. Updated: results/ladder-steps.json (sha and src of every step),
pr/pr_notes.json (docs_sha) and every old id in README.md. The result files keep what was measured:
a rewrite that leaves the trees unchanged does not change a number. Run pr/build_pr.py afterwards.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STEPS = os.path.join(ROOT, 'results', 'ladder-steps.json')
NOTES = os.path.join(HERE, 'pr_notes.json')
README = os.path.join(ROOT, 'README.md')
DOCS_SUBJECT = 'Document the performance behaviour and its configuration'


def git(repo, *args):
    return subprocess.run(['git', '-C', repo, *args], check=True, capture_output=True, text=True).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, help='checkout of the bundle with the rewritten branch')
    ap.add_argument('--range', default='19d06d30..perf/fpm-high-throughput')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    by_subject = {}
    for line in git(args.repo, 'log', '--reverse', '--abbrev=8', '--format=%h%x09%s', args.range).splitlines():
        sha, subject = line.split('\t', 1)
        if subject in by_subject:
            sys.exit(f'two commits with the subject "{subject}"')
        by_subject[subject] = sha

    steps = json.load(open(STEPS))
    notes = json.load(open(NOTES))
    renamed = {}
    for step in steps[1:]:
        new = by_subject.get(step['subject'])
        if not new:
            sys.exit(f"no commit in {args.range} with the subject \"{step['subject']}\"")
        renamed[step['sha']] = new
        step['sha'] = new
        step['src'] = f"bundle/ladder/{step['name']}-{new}/src"
    steps[0]['src'] = f"bundle/ladder/{steps[0]['name']}-{steps[0]['sha']}/src"
    if DOCS_SUBJECT not in by_subject:
        sys.exit(f'no commit in {args.range} with the subject "{DOCS_SUBJECT}"')
    renamed[notes['docs_sha']] = by_subject[DOCS_SUBJECT]
    notes['docs_sha'] = by_subject[DOCS_SUBJECT]

    readme = open(README).read()
    for old, new in renamed.items():
        print(f'{old} -> {new}' if old != new else f'{old} unchanged')
        readme = readme.replace(old, new)
    if args.dry_run:
        return
    json.dump(steps, open(STEPS, 'w'), indent=1)
    open(STEPS, 'a').write('\n')
    json.dump(notes, open(NOTES, 'w'), indent=2, ensure_ascii=False)
    open(NOTES, 'a').write('\n')
    open(README, 'w').write(readme)


if __name__ == '__main__':
    main()
