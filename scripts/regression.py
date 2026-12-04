#!/usr/bin/env python3
"""Differential regression check: every variant has to behave exactly like the first one.

Runs against the FPM stack (docker compose up) with whatever schema it was started with and
compares, byte by byte:

  http   status and body of the benchmark queries, the introspection query and a set of requests
         that fail (syntax, validation, variables, unknown operation, transport). Every request is
         sent three times: where the document cache is enabled it stores a document the second
         time it comes, so the third request is the one answered from the cache.
  cli    output of graphql:dump-schema (JSON and SDL) and graphql:debug, and the generated type
         classes of the compiled container.

  scripts/regression.py                       # baseline, optimized, cached
  scripts/regression.py --variants baseline,optimized --verbose

Exit code 1 when anything differs.
"""
import argparse, glob, hashlib, http.client, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PORTS = {'baseline': 8081, 'optimized': 8082, 'cached': 8083}

INTROSPECTION = """query IntrospectionQuery { __schema { queryType { name } mutationType { name } subscriptionType { name }
 types { ...FullType } directives { name description locations args { ...InputValue } } } }
fragment FullType on __Type { kind name description
 fields(includeDeprecated: true) { name description args { ...InputValue } type { ...TypeRef } isDeprecated deprecationReason }
 inputFields { ...InputValue } interfaces { ...TypeRef }
 enumValues(includeDeprecated: true) { name description isDeprecated deprecationReason } possibleTypes { ...TypeRef } }
fragment InputValue on __InputValue { name description type { ...TypeRef } defaultValue }
fragment TypeRef on __Type { kind name ofType { kind name ofType { kind name ofType { kind name ofType { kind name } } } } }"""


def http_cases(schema):
    """(name, method, path, body or None, content type)"""
    cases = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'queries', '*.json'))):
        name = os.path.basename(path)[:-5]
        if name == 'ping' or name.startswith('attr-') == (schema == 'attribute'):
            cases.append((name, 'POST', '/graphql/', open(path, 'rb').read(), 'application/json'))

    def q(name, query, variables=None, operation=None, **extra):
        payload = {'query': query}
        if variables is not None:
            payload['variables'] = variables
        if operation is not None:
            payload['operationName'] = operation
        payload.update(extra)
        cases.append((name, 'POST', '/graphql/', json.dumps(payload).encode(), 'application/json'))

    q('introspection', INTROSPECTION)
    q('typename', '{ __typename }')
    q('type lookup', '{ __type(name: "Query") { name fields { name } } a: __type(name: "RootQuery") { name fields { name } } }')
    q('aliases and fragments', 'query Q { a: ping b: ping ...F } fragment F on Query { c: ping }' if schema != 'attribute'
      else 'query Q { a: ping b: ping ...F } fragment F on RootQuery { c: ping }')
    q('two operations', 'query A { ping } query B { b: ping }', operation='B')
    q('error: syntax', '{ ping ')
    q('error: unknown field', '{ ping nope }')
    q('error: unknown argument', '{ ping(foo: 1) }')
    q('error: unknown operation', 'query A { ping }', operation='Nope')
    q('error: operation name required', 'query A { ping } query B { ping }')
    q('error: unused variable', 'query A($id: ID) { ping }', variables={'id': '1'})
    q('error: undefined variable', '{ __type(name: $name) { name } }')
    q('error: unknown fragment', '{ ...Nope }')
    q('error: subscription', 'subscription { ping }')
    q('error: empty query', '')
    q('error: type definition in the document', '{ ping } type Extra { a: Int }')
    q('error: schema extension in the document', '{ ping } extend schema { query: Extra }')
    q('error: fragment cycle', '{ ...A } fragment A on %s { ...B } fragment B on %s { ...A }' % (('RootQuery',) * 2 if schema == 'attribute' else ('Query',) * 2))
    q('same document, other operation', 'query A { ping } query B { b: ping }', operation='A')
    q('document longer than the cache accepts', '{ ' + ' '.join(f'p{i}: ping' for i in range(2000)) + ' }')
    q('variables: unused value sent', '{ ping }', variables={'x': 1})
    q('directives', 'query Q($yes: Boolean!) { a: ping @include(if: $yes) b: ping @skip(if: $yes) }', variables={'yes': True})
    q('directives, other variables', 'query Q($yes: Boolean!) { a: ping @include(if: $yes) b: ping @skip(if: $yes) }', variables={'yes': False})
    cases.append(('error: no query', 'POST', '/graphql/', b'{}', 'application/json'))
    cases.append(('error: invalid json', 'POST', '/graphql/', b'{"query": ', 'application/json'))
    cases.append(('get', 'GET', '/graphql/?query=%7B%20ping%20%7D', None, None))
    cases.append(('graphql content type', 'POST', '/graphql/', b'{ ping }', 'application/graphql'))
    cases.append(('batch', 'POST', '/graphql/batch', json.dumps([{'id': '1', 'query': '{ ping }'}, {'id': '2', 'query': '{ nope }'}]).encode(), 'application/json'))
    if schema == 'attribute':
        q('error: wrong argument type', '{ entity5(id: "x") { id } }')
        q('error: missing argument', '{ entity5 { id } }')
        q('error: wrong variable', 'query Q($id: Int!) { entity5(id: $id) { id } }', variables={'id': 'x'})
        q('error: invalid enum', '{ entity5List(limit: 1, status: Nope) { id } }')
        q('error: invalid input', 'mutation M($input: Entity5Input!) { updateEntity5(id: 1, input: $input) { id } }', variables={'input': {'nope': 1}})
        q('deep', '{ entity0(id: 1) { next { next { id name status label(prefix: "x") related { id } } } } }')
        q('many root fields', '{ ' + ' '.join(f'e{i}: entity{i}(id: {i}) {{ id name }}' for i in range(0, 60, 3)) + ' }')
    else:
        q('error: wrong argument type', '{ product(id: {a: 1}) { id } }')
        q('error: missing argument', '{ product { id } }')
        q('error: wrong variable', 'query Q($id: ID!) { product(id: $id) { id } }', variables={'id': None})
        q('error: resolver throws', '{ boom ping }')
        q('error: invalid input', 'mutation M($input: ReviewInput!) { addReview(input: $input) { id } }', variables={'input': {'nope': 1}})
        q('viewer', '{ viewer { id name email } }')
        q('many root fields', '{ ' + ' '.join(f'f{i}: filler{i}(id: "{i}") {{ __typename }}' for i in range(0, 60, 3)) + ' }')
    return cases


def send(port, method, path, body, content_type):
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=60)
    conn.request(method, path, body=body, headers={'Content-Type': content_type} if content_type else {})
    r = conn.getresponse()
    data = r.read()
    conn.close()
    return r.status, data


def cli(variant, command):
    proc = subprocess.run(['docker', 'compose', 'exec', '-T', f'fpm-{variant}', 'sh', '-c', command], cwd=ROOT, capture_output=True)
    return proc.returncode, proc.stdout


CLI_CASES = [
    ('graphql:dump-schema (json)', 'php bin/console graphql:dump-schema --env=prod --no-debug --file=/tmp/schema.json >/dev/null && cat /tmp/schema.json'),
    ('graphql:dump-schema (sdl)', 'php bin/console graphql:dump-schema --env=prod --no-debug --format=graphql --file=/tmp/schema.graphql >/dev/null && cat /tmp/schema.graphql'),
    ('graphql:debug', 'php bin/console graphql:debug --env=prod --no-debug'),
    ('generated type classes', 'cd var/cache/prod/overblog/graphql-bundle/__definitions__ && find . -type f | sort | xargs cat'),
    ('list of generated files', 'cd var/cache/prod/overblog/graphql-bundle/__definitions__ && find . -type f | sort'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variants', default='baseline,optimized,cached')
    ap.add_argument('--skip-cli', action='store_true')
    ap.add_argument('--verbose', action='store_true')
    ap.add_argument('--out', default='')
    args = ap.parse_args()
    variants = args.variants.split(',')
    base = variants[0]

    status, data = send(PORTS[base], 'POST', '/graphql/', b'{"query": "{ __schema { queryType { name } } }"}', 'application/json')
    schema = 'attribute' if b'RootQuery' in data else 'yaml'
    rows, failed = [], 0

    for name, method, path, body, content_type in http_cases(schema):
        for attempt in (1, 2, 3):
            answers = {v: send(PORTS[v], method, path, body, content_type) for v in variants}
            same = all(answers[v] == answers[base] for v in variants)
            failed += not same
            rows.append((f'http: {name} (#{attempt})', answers[base][0], len(answers[base][1]), hashlib.md5(answers[base][1]).hexdigest()[:8], same))
            if not same or args.verbose:
                for v in variants:
                    if args.verbose or answers[v] != answers[base]:
                        print(f'  {name} #{attempt} {v}: HTTP {answers[v][0]} {answers[v][1][:400]!r}')

    if not args.skip_cli:
        for name, command in CLI_CASES:
            answers = {v: cli(v, command) for v in variants}
            same = all(answers[v] == answers[base] for v in variants) and answers[base][0] == 0 and len(answers[base][1]) > 0
            failed += not same
            rows.append((f'cli: {name}', answers[base][0], len(answers[base][1]), hashlib.md5(answers[base][1]).hexdigest()[:8], same))
            if not same:
                for v in variants:
                    print(f'  {name} {v}: exit {answers[v][0]}, {len(answers[v][1])} bytes, {hashlib.md5(answers[v][1]).hexdigest()[:8]}')

    lines = [f'Schema: {schema}. Variants compared with `{base}`: ' + ', '.join(v for v in variants if v != base) + '.', '',
             '| check | status / exit code | bytes | md5 | identical |', '|---|--:|--:|---|---|']
    lines += [f"| {name} | {status} | {size} | {digest} | {'yes' if same else '**NO**'} |" for name, status, size, digest, same in rows]
    lines += ['', f'{len(rows) - failed} of {len(rows)} checks identical.']
    table = '\n'.join(lines)
    print(table)
    if args.out:
        open(args.out, 'w').write(table + '\n')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
