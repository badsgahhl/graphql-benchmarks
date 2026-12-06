## With a database and a cache behind the resolvers

The scenarios above have no I/O: they show the cost of the bundle and nothing else. This one puts it into
proportion. Seven operations of a web shop (`BENCH_SCHEMA=shop`: the YAML schema plus 14 shop types), resolvers
on MariaDB 11.8 and Memcached, nested lists batched with `Deferred`, variables changing with every request
(`scripts/shop.py`). 8 FPM workers per variant, `cache:warmup`, authoritative class map, OPcache without
timestamp validation, preloading, tracing JIT.

| scenario | CPU `master` | this branch | + document cache | waiting for MariaDB + Memcached | round trips | peak heap `master` → branch |
|---|--:|--:|--:|--:|--:|--:|
| `home` | 3.41 ms | 3.21 ms (-6 %) | 2.72 ms (-20 %) | 1.01 ms | 4 | 2003 → 1396 KiB (-30 %) |
| `listing` | 2.83 ms | 2.61 ms (-8 %) | 2.11 ms (-26 %) | 1.15 ms | 4 | 1904 → 1297 KiB (-32 %) |
| `product` | 2.92 ms | 2.70 ms (-8 %) | 2.13 ms (-27 %) | 1.81 ms | 5 | 1946 → 1339 KiB (-31 %) |
| `search` | 2.52 ms | 2.29 ms (-9 %) | 1.86 ms (-26 %) | 3.15 ms | 4 | 1857 → 1248 KiB (-33 %) |
| `account` | 2.92 ms | 2.71 ms (-7 %) | 2.35 ms (-20 %) | 1.32 ms | 5 | 2157 → 1537 KiB (-29 %) |
| `cart-add` | 2.19 ms | 1.97 ms (-10 %) | 1.60 ms (-27 %) | 0.90 ms | 6 | 1499 → 884 KiB (-41 %) |
| `checkout` | 2.41 ms | 2.16 ms (-10 %) | 1.81 ms (-25 %) | 1.13 ms | 8 | 1505 → 896 KiB (-40 %) |

Responses of the variants: identical in every scenario.

| traffic mix | requests/s | latency p50 | latency p99 | failed |
|---|--:|--:|--:|--:|
| `master` | 861 | 18.2 ms | 28.6 ms | 0 of 51914 |
| this branch | 927 (+8 %) | 16.9 ms (-7 %) | 26.8 ms (-6 %) | 0 of 55508 |
| + document cache | 1038 (+21 %) | 15.1 ms (-17 %) | 24.2 ms (-15 %) | 0 of 61291 |

Mix: 30 % listing, 25 % product, 15 % home, 10 % search, 10 % account, 5 % cart-add, 5 % checkout; `wrk -t2 -c16`, 20 s x 3 rounds, one variant at a time, load generator and databases on the same 4 cores.

What this shows: waiting for the backends is a quarter to two thirds of the wall time of these requests,
the rest is PHP, and there the gain stays visible. CPU per request -6 to -10 %, wall time -4 to -9 %, peak
heap -29 to -41 %; with the document cache CPU -20 to -27 %. The mix runs 8 % faster, 21 % with the document
cache. With OPcache alone the picture is the same (CPU -8 to -11 %, mix +8 % / +15 %). The variables change
with every request: the document cache is keyed by the document, not by the request.

All configurations: [`results/shop.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/shop.md)
