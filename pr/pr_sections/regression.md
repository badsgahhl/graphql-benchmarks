## Regression checks against `master`

Five checks that do not rely on the new tests of this branch. Scripts and outputs are in the benchmark
repository.

| Check | What it compares | Result |
|---|---|---|
| Test suite of `master` (`scripts/baseline-tests.sh`) | The 714 tests of `master`, unmodified, run against the source of this branch | 701 pass, 8 are skipped, 5 fail, all in `InheritanceTest`: it reads the container parameter `overblog_graphql_types.config` (commit 10). With `expose_types_config_parameter: true` in that test app none fails (8 skipped). No test of `master` notices commit 8. |
| Test apps of the bundle (`scripts/testcases-diff.py`) | Each of the 37 test apps under `tests/Functional/App/config` booted with both sources on an empty cache: generated type classes, SDL and introspection result of every schema, aliases and options of the type, query and mutation resolvers | No difference. 34 boot, 3 are meant to fail and fail with the same error. |
| HTTP and CLI (`scripts/regression.py`), YAML schema | 39 requests, each three times, and 5 CLI outputs; YAML schema with 300 filler types; `master`, this branch, this branch with the document cache | All 122 comparisons identical ([`results/workstation/regression-yaml-300.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/workstation/regression-yaml-300.md)). |
| HTTP and CLI (`scripts/regression.py`), attribute schema | 39 requests, each three times, and 5 CLI outputs; attribute schema with 300 entities; `master`, this branch, this branch with the document cache | All 122 comparisons identical ([`results/workstation/regression-attribute-300.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/workstation/regression-attribute-300.md)). |
| Benchmarks | Every ladder step, every matrix cell and every cold start compares the response bodies of the variants | Identical everywhere. |

`regression.py` sends each request three times to `master`, this branch and this branch with the document
cache: the cache stores a document the second time it sees it, so the third answer is the one served from
the cache. The requests are the benchmark queries, the full introspection query, and requests that must
fail or are special: syntax errors, unknown fields, wrong variable types, missing and unknown operation
names, a type definition or a schema extension inside the document, a fragment cycle, the same document
with another operation, a document longer than the cache accepts, unused variables, `@skip` / `@include`
with two sets of variables, malformed JSON, a body without a query, the `application/graphql` content type, GET, and a batch with a failing entry. The CLI part compares
`graphql:dump-schema` (JSON and SDL), `graphql:debug` and the generated type classes.
