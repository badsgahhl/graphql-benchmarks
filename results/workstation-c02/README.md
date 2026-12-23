# Item 2 alone on master (2026-12-23)

Registering types, queries and mutations as constant maps behind a service locator (commit 2), on top
of `master` `62f4f254`, against that `master`. nginx + PHP-FPM (4 workers), OPcache on, no preload, no
JIT. Metrics pass of `scripts/bench.py` through `runtime_pair()` of `scripts/ladder.py`: CPU time p50
and peak heap read inside the process, 3 rounds of 300 sequential requests per query. Quiet machine
(load 0.65 to 1.17).

Per schema three pairs: `master` against itself (A/A), `master` -> `c02`, and `c02` -> `master` with
the sides swapped. `runtime.md` has all of them, `runtime-*.json` the raw summaries.

Result, attribute schema with 1000 entities (4002 types): CPU -11 to -19 %, peak heap -20 to -29 % per
GraphQL request. YAML schema with 300 filler types: CPU 0 to -11 %, peak heap -23 to -34 %. A/A at most
2 %, the swapped run shows the same, responses byte-identical.
