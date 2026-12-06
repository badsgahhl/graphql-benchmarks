#!/usr/bin/env python3
"""Assembles the PR description from pr-body.tpl.md, pr_commits.py, pr_sections/ and the ladder results.

  pr/build_pr.py --tests "899 tests, 3452 assertions" > pr/pr-body.md
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pr_commits import COMMITS  # noqa: E402

# PR_RESULTS=results/other-machine renders the description from the runs of another directory
R = os.environ.get('PR_RESULTS') or os.path.join(os.path.dirname(HERE), 'results')
MIB = 1048576


def load(name):
    path = f'{R}/{name}'
    return json.load(open(path)) if os.path.exists(path) else None


steps = load('ladder-steps.json')
compile_ = {r['variant']: r for r in load('ladder-compile-1000.json')}
runtime = {}
for tag in ('yaml-300', 'attribute-1000'):
    data = load(f'ladder-runtime-{tag}.json')
    runtime[tag] = {(r['parent'], r['child']): r for r in data} if data else {}


def pct(a, b, digits=0):
    if not a:
        return ''
    v = (b / a - 1) * 100
    if abs(v) < 0.5 and digits == 0:
        return '±0 %'
    return f'{v:+.{digits}f} %'


def runtime_rows(summary, a='baseline', b='optimized'):
    rows = []
    for s, v in summary.items():
        x, y = v[a], v[b]
        rows.append(f"| `{s}` | {x['cpu_ms_p50']:.2f} → {y['cpu_ms_p50']:.2f} ms ({pct(x['cpu_ms_p50'], y['cpu_ms_p50'])}) "
                    f"| {x['peak_mem_kib']:.0f} → {y['peak_mem_kib']:.0f} KiB ({pct(x['peak_mem_kib'], y['peak_mem_kib'])}) |")
    return rows


def runtime_table(tag, parent, child):
    r = runtime[tag].get((parent, child))
    if not r:
        return None
    out = ['| scenario | CPU per request (p50) | peak heap per request |', '|---|--:|--:|'] + runtime_rows(r['summary'])
    if not r['identical_responses']:
        out.append('\n**RESPONSES DIFFER**')
    return '\n'.join(out)


def bench_table(file, a, b, config='opcache'):
    d = load(file)
    if not d:
        return None
    summary = {s: v for s, v in d['results'][config].items() if s != 'noop'}
    return '\n'.join(['| scenario | CPU per request (p50) | peak heap per request |', '|---|--:|--:|'] + runtime_rows(summary, a, b))


def compile_table(parent, child):
    a, b = compile_[parent], compile_[child]
    ma, mb = a['median'], b['median']
    ca, cb = a['artifacts']['container_php']['bytes'] / MIB, b['artifacts']['container_php']['bytes'] / MIB
    out = ('| wall | peak heap | peak RSS | dumped container |\n|--:|--:|--:|--:|\n'
           f"| {ma['wall_ms'] / 1000:.2f} → {mb['wall_ms'] / 1000:.2f} s ({pct(ma['wall_ms'], mb['wall_ms'])}) "
           f"| {ma['heap_peak'] / MIB:.1f} → {mb['heap_peak'] / MIB:.1f} MiB ({pct(ma['heap_peak'], mb['heap_peak'])}) "
           f"| {ma['rss_peak'] / MIB:.1f} → {mb['rss_peak'] / MIB:.1f} MiB ({pct(ma['rss_peak'], mb['rss_peak'])}) "
           f"| {ca:.1f} → {cb:.1f} MiB |")
    if a['definitions_hash'] != b['definitions_hash']:
        out += '\n\n**GENERATED TYPES DIFFER**'
    return out


BLOCKS = {
    'yaml': ('Request path, YAML schema (300 filler types), parent → commit:', lambda p, c: runtime_table('yaml-300', p, c)),
    'attribute': ('Request path, attribute schema (1000 entities, 3002 types), parent → commit:', lambda p, c: runtime_table('attribute-1000', p, c)),
    'compile': ('Cold `cache:warmup`, attribute schema (1000 entities), `prod`, parent → commit:', compile_table),
    'yaml-cached': ('Request path, YAML schema, end of the branch without → with `document_cache` (APCu pool):', lambda p, c: bench_table('matrix-yaml-300.json', 'optimized', 'cached')),
    'attribute-cached': ('Request path, attribute schema (1000 entities), end of the branch without → with `document_cache` (APCu pool):', lambda p, c: bench_table('matrix-attribute-1000.json', 'optimized', 'cached')),
}


def one_line(tag, parent, child, scenarios):
    """Compact 'no measurable change' line for the blocks a commit is not about."""
    r = runtime[tag].get((parent, child))
    if not r:
        return None
    parts = []
    for s in scenarios:
        v = r['summary'].get(s)
        if v:
            parts.append(f"`{s}` {pct(v['baseline']['cpu_ms_p50'], v['optimized']['cpu_ms_p50'], 1)}")
    return ', '.join(parts)


def baseline_text(name, parent, child, show):
    psha = parent['sha']
    what = 'fork `master`' if parent['name'] == 'c00' else f"the parent commit `{psha}`"
    bits = []
    if 'compile' in show:
        m = compile_[parent['name']]
        bits.append(f"cold `cache:warmup` at 1000 entities {m['median']['wall_ms'] / 1000:.2f} s, peak heap {m['median']['heap_peak'] / MIB:.1f} MiB, "
                    f"dumped container {m['artifacts']['container_php']['bytes'] / MIB:.1f} MiB")
    for tag, key, scenarios in (('yaml-300', 'yaml', ('ping', 'list')), ('attribute-1000', 'attribute', ('ping', 'attr-list'))):
        r = runtime[tag].get((parent['name'], child['name']))
        if key in show and r:
            s = ', '.join(f"`{x}` {r['summary'][x]['baseline']['cpu_ms_p50']:.2f} ms / {r['summary'][x]['baseline']['peak_mem_kib']:.0f} KiB" for x in scenarios if x in r['summary'])
            bits.append(f"{'YAML' if key == 'yaml' else 'attribute'} schema {s}")
    if any(k.endswith('-cached') for k in show):
        bits.append('the same code with the cache switched off (it is opt-in, so parent → commit shows no difference with the default configuration)')
    return f"Measured against {what}: " + '; '.join(bits) + '.'


def commit_section(i, parent, child, extra_notes):
    c = COMMITS[child['name']]
    show = c['show']
    out = [f"<details>\n<summary><b>{i}. {child['subject']}</b> &nbsp;<code>{child['sha']}</code> — breaking: {c['bc']}</summary>\n"]
    out += ['#### Observation\n', c['observation'], '']
    out += ['#### Hypothesis\n', c['hypothesis'], '']
    out += ['#### Baseline\n', baseline_text(child['name'], parent, child, show), '']
    out += ['#### Improved by\n', c['change'], '']
    out += ['#### Benchmarks\n']
    for key in show:
        title, fn = BLOCKS[key]
        table = fn(parent['name'], child['name'])
        if table:
            out += [title, '', table, '']
    rest = []
    if 'yaml' not in show and 'yaml-cached' not in show:
        line = one_line('yaml-300', parent['name'], child['name'], ('ping', 'product', 'list'))
        if line:
            rest.append(f'request path, YAML schema, CPU: {line}')
    if 'attribute' not in show and 'attribute-cached' not in show:
        line = one_line('attribute-1000', parent['name'], child['name'], ('ping', 'attr-entity', 'attr-list'))
        if line:
            rest.append(f'request path, attribute schema, CPU: {line}')
    if 'compile' not in show:
        a, b = compile_[parent['name']], compile_[child['name']]
        rest.append(f"cold `cache:warmup`: peak heap {a['median']['heap_peak'] / MIB:.1f} → {b['median']['heap_peak'] / MIB:.1f} MiB, "
                    f"wall {a['median']['wall_ms'] / 1000:.1f} → {b['median']['wall_ms'] / 1000:.1f} s (not touched by this commit, see the note on timing noise)")
    if rest:
        out += ['Not the target of this commit (within noise unless stated): ' + '; '.join(rest) + '.', '']
    if extra_notes.get(child['name']):
        out += [extra_notes[child['name']], '']
    out += ['#### Breaking change?\n', c['breaking'], '', '</details>\n']
    return '\n'.join(out)


def summary():
    first, last = steps[0]['name'], steps[-1]['name']
    out = []
    for tag, title in (('yaml-300', 'YAML schema (300 filler types)'), ('attribute-1000', 'attribute schema (1000 entities, 3002 types)')):
        t = runtime_table(tag, first, last)
        if t:
            out += [f'**Request path, {title}** — OPcache on, no preload, no JIT:', '', t, '']
    out += ['**Cold `cache:warmup`, attribute schema (1000 entities = 4002 attribute classes), `prod`:**', '', compile_table(first, last), '']
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tests', default='899 tests, 3452 assertions')
    ap.add_argument('--notes', default=os.path.join(HERE, 'pr_notes.json'), help='JSON: {"c09": "markdown appended to the benchmarks of the commit", "summary": "...", "after": "..."}')
    args = ap.parse_args()
    notes = json.load(open(args.notes)) if os.path.exists(args.notes) else {}

    body = open(os.path.join(HERE, 'pr-body.tpl.md')).read()
    listing, sections = [], []
    for i in range(1, len(steps)):
        parent, child = steps[i - 1], steps[i]
        c = COMMITS[child['name']]
        listing.append(f"{i}. `{child['sha']}` {child['subject']} — breaking: {c['bc']}")
        sections.append(commit_section(i, parent, child, notes))
    listing.append(f"{len(steps)}. `{notes.get('docs_sha', '')}` Document the performance behaviour and its configuration — docs only")
    body = body.replace('@@TESTS@@', args.tests)
    for name in re.findall(r'@@SECTION:([a-z]+)@@\n', body):
        path = os.path.join(HERE, 'pr_sections', name + '.md')
        body = body.replace(f'@@SECTION:{name}@@\n', open(path).read().rstrip('\n') + '\n\n' if os.path.exists(path) else '')
    body = body.replace('@@SUMMARY@@', summary() + notes.get('summary', ''))
    body = body.replace('@@COMMIT_LIST@@', '\n'.join(listing) + '\n\nEach section below: Observation → Hypothesis → Baseline → Improved by → Benchmarks → Breaking change?')
    body = body.replace('@@COMMITS@@', '\n'.join(sections) + notes.get('after', ''))
    sys.stdout.write(body)


if __name__ == '__main__':
    main()
