## With a database and a cache behind the resolvers

The scenarios above have no I/O: they show the cost of the bundle and nothing else. This one puts it into
proportion. Seven operations of a web shop (`BENCH_SCHEMA=shop`: the YAML schema plus 14 shop types), resolvers
on MariaDB 11.8 and Memcached, nested lists batched with `Deferred`, variables changing with every request
(`scripts/shop.py`). 8 FPM workers per variant, `cache:warmup`, authoritative class map, OPcache without
timestamp validation, preloading, tracing JIT.

| scenario | CPU `master` | this branch | + document cache | waiting for MariaDB + Memcached | round trips | peak heap `master` → branch |
|---|--:|--:|--:|--:|--:|--:|
| `home` | 2.40 ms | 2.21 ms (-8 %) | 1.87 ms (-22 %) | 0.73 ms | 4 | 2003 → 1396 KiB (-30 %) |
| `listing` | 2.01 ms | 1.84 ms (-9 %) | 1.53 ms (-24 %) | 0.84 ms | 4 | 1904 → 1297 KiB (-32 %) |
| `product` | 2.06 ms | 1.90 ms (-8 %) | 1.50 ms (-27 %) | 1.35 ms | 5 | 1946 → 1339 KiB (-31 %) |
| `search` | 1.71 ms | 1.54 ms (-10 %) | 1.28 ms (-25 %) | 2.41 ms | 4 | 1857 → 1248 KiB (-33 %) |
| `account` | 2.09 ms | 1.93 ms (-8 %) | 1.68 ms (-20 %) | 1.02 ms | 5 | 2157 → 1537 KiB (-29 %) |
| `cart-add` | 1.50 ms | 1.37 ms (-9 %) | 1.11 ms (-26 %) | 0.67 ms | 6 | 1513 → 911 KiB (-40 %) |
| `checkout` | 1.71 ms | 1.57 ms (-8 %) | 1.34 ms (-21 %) | 0.96 ms | 8 | 1505 → 896 KiB (-40 %) |

Responses of the variants: identical in every scenario.

| traffic mix | requests/s | latency p50 | latency p99 | failed |
|---|--:|--:|--:|--:|
| `master` | 2251 | 7.0 ms | 9.6 ms | 0 of 135107 |
| this branch | 2469 (+10 %) | 6.3 ms (-9 %) | 8.7 ms (-9 %) | 0 of 147732 |
| + document cache | 2695 (+20 %) | 5.8 ms (-17 %) | 8.3 ms (-14 %) | 0 of 162652 |

Mix: 30 % listing, 25 % product, 15 % home, 10 % search, 10 % account, 5 % cart-add, 5 % checkout; `wrk -t2 -c16`, 20 s x 3 rounds, one variant at a time, load generator and databases on the same machine.

What this shows: waiting for the backends is a quarter to two thirds of the wall time of these requests,
the rest is PHP, and there the gain stays visible. CPU per request -8 to -10 %, wall time -5 to -8 %, peak
heap -29 to -40 %; with the document cache CPU -20 to -27 %. The mix runs 10 % faster, 20 % with the document
cache. With OPcache alone the picture is the same (CPU -7 to -10 %, mix +10 % / +23 %). The variables change
with every request: the document cache is keyed by the document, not by the request.

All configurations: [`results/workstation/shop.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/workstation/shop.md)
