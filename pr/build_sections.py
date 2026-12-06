#!/usr/bin/env python3
"""Writes the PR sections that are tables of the benchmark results (pr_sections/*.md).

  build_sections.py            # matrix.md, coldstart.md, regression.md from what exists in results/
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
# PR_RESULTS=results/other-machine renders the description from the runs of another directory
R = os.environ.get('PR_RESULTS') or os.path.join(os.path.dirname(HERE), 'results')
OUT = os.path.join(HERE, 'pr_sections')
# links and link texts follow the directory the runs are read from (results/ or results/<machine>/)
RES = os.path.relpath(os.path.abspath(R), os.path.dirname(HERE)).replace(os.sep, '/')
REPO = f'https://github.com/badsgahhl/graphql-benchmarks/blob/main/{RES}'

CONFIG_LABEL = {
    'no-opcache': 'no OPcache',
    'opcache': 'OPcache',
    'preload': 'OPcache + preload',
    'jit': 'OPcache + JIT',
    'preload-jit': 'OPcache + preload + JIT',
}


def load(name):
    path = f'{R}/{name}'
    return json.load(open(path)) if os.path.exists(path) else None


def pct(a, b):
    if not a:
        return ''
    v = (b / a - 1) * 100
    return '±0 %' if abs(v) < 0.5 else f'{v:+.0f} %'


def matrix_table(data, scenarios, key, fmt, unit):
    lines = ['| configuration | scenario | `master` | this branch | + document cache |', '|---|---|--:|--:|--:|']
    for config, summary in data['results'].items():
        for s in scenarios:
            v = summary[s]
            b, o, c = v['baseline'][key], v['optimized'][key], v.get('cached', {}).get(key)
            if b is None:
                continue
            cached = f'{fmt.format(c)} {unit} ({pct(b, c)})' if c is not None else '-'
            lines.append(f'| {CONFIG_LABEL[config]} | `{s}` | {fmt.format(b)} {unit} | {fmt.format(o)} {unit} ({pct(b, o)}) | {cached} |')
    return '\n'.join(lines)


def matrix():
    parts = ['## Does it still matter with OPcache, preloading and the JIT?', '',
             'Same benchmark, FPM restarted with five runtime configurations; `master`, this branch and this branch',
             'with the document cache on APCu are compared inside each configuration (`scripts/matrix.py`).', '']
    found = False
    for file, title, scenarios in (('matrix-yaml-300.json', 'YAML schema (300 filler types)', ('ping', 'product', 'list')),
                                   ('matrix-attribute-1000.json', 'Attribute schema (1000 entities, 3002 types)', ('ping', 'attr-entity', 'attr-list'))):
        data = load(file)
        if not data:
            continue
        found = True
        name = file[:-5]
        parts += [f'<details>\n<summary><b>{title}</b>: CPU per request (p50) in every configuration</summary>\n',
                  matrix_table(data, scenarios, 'cpu_ms_p50', '{:.2f}', 'ms'), '',
                  f'All scenarios, peak heap and throughput: [`{RES}/{name}.md`]({REPO}/{name}.md)', '', '</details>', '']
    note = os.path.join(OUT, 'matrix-note.md')
    if os.path.exists(note):
        parts += [open(note).read().rstrip('\n'), '']
    return '\n'.join(parts) if found else None


def cold_rows(data, variants=('baseline', 'optimized')):
    label = {'baseline': '`master`', 'optimized': 'this branch', 'cached': '+ document cache'}
    lines = ['| | variant | first request | its peak heap | slowest of requests 2-8 | warm |', '|---|---|--:|--:|--:|--:|']
    for mode, title in (('cold-container', 'empty `var/cache`'), ('cold-requests', 'warmed cache, FPM just started')):
        s = data['summary'].get(mode)
        if not s:
            continue
        b = s['baseline']
        for v in variants:
            if v not in s:
                continue
            x = s[v]

            def cell(key, fmt, scale=1.0, unit=''):
                text = fmt.format(x[key] / scale) + unit
                return text if v == 'baseline' else f'{text} ({pct(b[key], x[key])})'
            lines.append(f"| {title} | {label[v]} | {cell('first_wall_ms', '{:.0f}', 1, ' ms')} | {cell('first_mem_kib', '{:.1f}', 1024, ' MiB')} | "
                         f"{cell('next_max_wall_ms', '{:.1f}', 1, ' ms')} | {cell('warm_wall_ms', '{:.2f}', 1, ' ms')} |")
    return '\n'.join(lines)


def coldstart():
    parts = ['## Cold container, cold requests, warm requests', '',
             'Fresh FPM containers per run, nothing is requested before the measured first request (`scripts/coldstart.py`,',
             'median of 3 runs, OPcache on). "Empty `var/cache`": the first request compiles the container and generates',
             'the types. "Warmed cache": `cache:warmup` ran, but OPcache, realpath cache and APCu are empty. Requests 2-8',
             'are the first requests of the other FPM workers.', '']
    found = False
    for file, title in (('coldstart-attribute-1000.json', 'Attribute schema (1000 entities), query `attr-entity`'),
                        ('coldstart-attribute-1000-preload.json', 'Attribute schema (1000 entities), with `opcache.preload`')):
        data = load(file)
        if not data:
            continue
        found = True
        parts += [f'**{title}**', '', cold_rows(data), '']
    note = os.path.join(OUT, 'coldstart-note.md')
    if os.path.exists(note):
        parts += [open(note).read().rstrip('\n'), '']
    parts += [f'YAML schema and the document cache variant: [`{RES}/coldstart-yaml-300.md`]({REPO}/coldstart-yaml-300.md), '
              f'[`coldstart-attribute-1000.md`]({REPO}/coldstart-attribute-1000.md).', '']
    return '\n'.join(parts) if found else None


def shop():
    data = load('shop.json')
    if not data:
        return None
    args, results = data['args'], data['results']
    variants = args['variants'].split(',')
    label = {'baseline': '`master`', 'optimized': 'this branch', 'cached': '+ document cache'}
    # the stack closest to production is shown, the other configurations are in the result file
    config = 'preload-jit' if 'preload-jit' in results else list(results)[-1]
    r = results[config]
    parts = ['## With a database and a cache behind the resolvers', '',
             'The scenarios above have no I/O: they show the cost of the bundle and nothing else. This one puts it into',
             'proportion. Seven operations of a web shop (`BENCH_SCHEMA=shop`: the YAML schema plus 14 shop types), resolvers',
             'on MariaDB 11.8 and Memcached, nested lists batched with `Deferred`, variables changing with every request',
             f"(`scripts/shop.py`). {args['workers']} FPM workers per variant, `cache:warmup`, authoritative class map, OPcache without",
             'timestamp validation, preloading, tracing JIT.', '']
    rows = ['| scenario | CPU `master` | this branch | + document cache | waiting for MariaDB + Memcached | round trips | peak heap `master` → branch |',
            '|---|--:|--:|--:|--:|--:|--:|']
    for scenario, per in r['scenarios'].items():
        b, o = per['baseline'], per['optimized']
        c = per.get('cached')
        cached = f"{c['cpu_ms_p50']:.2f} ms ({pct(b['cpu_ms_p50'], c['cpu_ms_p50'])})" if c else '-'
        rows.append(f"| `{scenario}` | {b['cpu_ms_p50']:.2f} ms | {o['cpu_ms_p50']:.2f} ms ({pct(b['cpu_ms_p50'], o['cpu_ms_p50'])}) | {cached} | "
                    f"{o['io_ms_p50']:.2f} ms | {o['io_calls']:.0f} | "
                    f"{b['peak_mem_kib']:.0f} → {o['peak_mem_kib']:.0f} KiB ({pct(b['peak_mem_kib'], o['peak_mem_kib'])}) |")
    parts += ['\n'.join(rows), '']
    different = [s for cfg in results.values() for s, e in cfg['equivalence'].items() if e['different']]
    parts += ['Responses of the variants: ' + ('identical in every scenario.' if not different else '**different** for ' + ', '.join(sorted(set(different))) + '.'), '']
    if r['mix']:
        rows = ['| traffic mix | requests/s | latency p50 | latency p99 | failed |', '|---|--:|--:|--:|--:|']
        b = r['mix'][variants[0]]
        for v in variants:
            x = r['mix'][v]
            d = (lambda key: '') if v == variants[0] else (lambda key: f' ({pct(b[key], x[key])})')
            rows.append(f"| {label.get(v, v)} | {x['rps']:.0f}{d('rps')} | {x['p50_ms']:.1f} ms{d('p50_ms')} | {x['p99_ms']:.1f} ms{d('p99_ms')} | {x['errors']} of {x['responses']} |")
        parts += ['\n'.join(rows), '',
                  f"Mix: 30 % listing, 25 % product, 15 % home, 10 % search, 10 % account, 5 % cart-add, 5 % checkout; `wrk -t{args['threads']} -c{args['conns']}`, "
                  f"{args['duration']} s x {args['rounds']} rounds, one variant at a time, load generator and databases on the same machine.", '']
    note = os.path.join(OUT, 'shop-note.md')
    if os.path.exists(note):
        parts += [open(note).read().rstrip('\n'), '']
    parts += [f'All configurations: [`{RES}/shop.md`]({REPO}/shop.md)', '']
    return '\n'.join(parts)


def regression():
    import re
    tpl = os.path.join(OUT, 'regression.tpl.md')
    if not os.path.exists(tpl):
        return None
    text = open(tpl).read()
    for key, file, what in (('YAML', 'regression-yaml-300.md', 'YAML schema with 300 filler types'), ('ATTR', 'regression-attribute-300.md', 'attribute schema with 300 entities')):
        path = f'{R}/{file}'
        if not os.path.exists(path):
            return None
        report = open(path).read()
        http = len(re.findall(r'^\| http: .*\(#1\)', report, re.M))
        cli = len(re.findall(r'^\| cli: ', report, re.M))
        ok, total = map(int, re.search(r'(\d+) of (\d+) checks identical', report).groups())
        text = text.replace(f'@@{key}_CASES@@', f'{http} requests, each three times, and {cli} CLI outputs; {what}; `master`, this branch, this branch with the document cache')
        text = text.replace(f'@@{key}_RESULT@@', (f'All {total} comparisons identical' if ok == total else f'**{total - ok} of {total} comparisons differ**')
                            + f' ([`{RES}/{file}`]({REPO}/{file})).')
    return text


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (('matrix', matrix), ('coldstart', coldstart), ('shop', shop), ('regression', regression)):
        text = fn()
        if text:
            open(os.path.join(OUT, name + '.md'), 'w').write(text.rstrip('\n') + '\n')
            print(name, 'written')


if __name__ == '__main__':
    main()
