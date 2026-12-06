Shop scenarios: 8 FPM workers per variant, 200 x 3 sequential requests per scenario and variant, mix: `wrk -t2 -c16 -d20s`, 3 rounds, median.

## OPcache

| scenario | variant | CPU p50 | wall p50 | waiting for MariaDB + Memcached | round trips | peak heap | response |
|---|---|--:|--:|--:|--:|--:|--:|
| `home` | `master` | 2.73 ms | 3.03 ms | 0.71 ms | 4 | 2019 KiB | 7.7 KiB |
| `home` | this branch | 2.52 ms (-7 %) | 2.83 ms (-7 %) | 0.70 ms | 4 | 1415 KiB (-30 %) | 7.7 KiB |
| `home` | + document cache | 2.09 ms (-23 %) | 2.37 ms (-22 %) | 0.70 ms | 4 | 1322 KiB (-35 %) | 7.7 KiB |
| `listing` | `master` | 2.24 ms | 2.69 ms | 0.87 ms | 4 | 1920 KiB | 4.8 KiB |
| `listing` | this branch | 2.05 ms (-8 %) | 2.50 ms (-7 %) | 0.85 ms | 4 | 1316 KiB (-31 %) | 4.8 KiB |
| `listing` | + document cache | 1.66 ms (-26 %) | 2.08 ms (-23 %) | 0.82 ms | 4 | 1294 KiB (-33 %) | 4.8 KiB |
| `product` | `master` | 2.23 ms | 3.12 ms | 1.36 ms | 5 | 1961 KiB | 1.0 KiB |
| `product` | this branch | 2.04 ms (-9 %) | 2.88 ms (-8 %) | 1.31 ms | 5 | 1357 KiB (-31 %) | 1.0 KiB |
| `product` | + document cache | 1.53 ms (-32 %) | 2.31 ms (-26 %) | 1.30 ms | 5 | 1315 KiB (-33 %) | 1.0 KiB |
| `search` | `master` | 1.87 ms | 3.87 ms | 2.42 ms | 4 | 1871 KiB | 1.6 KiB |
| `search` | this branch | 1.67 ms (-10 %) | 3.66 ms (-5 %) | 2.39 ms | 4 | 1267 KiB (-32 %) | 1.6 KiB |
| `search` | + document cache | 1.37 ms (-27 %) | 3.34 ms (-14 %) | 2.39 ms | 4 | 1221 KiB (-35 %) | 1.6 KiB |
| `account` | `master` | 2.28 ms | 2.82 ms | 1.01 ms | 5 | 2171 KiB | 2.8 KiB |
| `account` | this branch | 2.08 ms (-9 %) | 2.61 ms (-7 %) | 0.99 ms | 5 | 1554 KiB (-28 %) | 2.8 KiB |
| `account` | + document cache | 1.79 ms (-22 %) | 2.30 ms (-18 %) | 0.98 ms | 5 | 1493 KiB (-31 %) | 2.8 KiB |
| `cart-add` | `master` | 1.61 ms | 1.89 ms | 0.68 ms | 6 | 1529 KiB | 0.5 KiB |
| `cart-add` | this branch | 1.46 ms (-9 %) | 1.74 ms (-8 %) | 0.66 ms | 6 | 931 KiB (-39 %) | 0.6 KiB |
| `cart-add` | + document cache | 1.16 ms (-28 %) | 1.43 ms (-24 %) | 0.65 ms | 6 | 864 KiB (-43 %) | 0.6 KiB |
| `checkout` | `master` | 1.74 ms | 2.36 ms | 0.93 ms | 8 | 1523 KiB | 0.3 KiB |
| `checkout` | this branch | 1.57 ms (-10 %) | 2.19 ms (-7 %) | 0.91 ms | 8 | 918 KiB (-40 %) | 0.3 KiB |
| `checkout` | + document cache | 1.31 ms (-25 %) | 1.91 ms (-19 %) | 0.89 ms | 8 | 902 KiB (-41 %) | 0.3 KiB |

Responses of the variants: identical for every scenario (25 requests per scenario, before anything was written).

Traffic mix (30 % listing, 25 % product, 15 % home, 10 % search, 10 % account, 5 % cart-add, 5 % checkout):

| variant | requests/s | latency p50 | p90 | p99 | failed requests |
|---|--:|--:|--:|--:|--:|
| `master` | 2123 | 7.4 ms | 8.6 ms | 9.8 ms | 0 of 126958 |
| this branch | 2329 (+10 %) | 6.8 ms (-9 %) | 7.8 ms | 8.9 ms (-8 %) | 0 of 140038 |
| + document cache | 2616 (+23 %) | 6.0 ms (-19 %) | 7.1 ms | 8.2 ms (-16 %) | 0 of 157202 |

23912 orders were placed during this run.

## OPcache + preload + JIT

| scenario | variant | CPU p50 | wall p50 | waiting for MariaDB + Memcached | round trips | peak heap | response |
|---|---|--:|--:|--:|--:|--:|--:|
| `home` | `master` | 2.40 ms | 2.70 ms | 0.74 ms | 4 | 2003 KiB | 7.7 KiB |
| `home` | this branch | 2.21 ms (-8 %) | 2.53 ms (-6 %) | 0.73 ms | 4 | 1396 KiB (-30 %) | 7.7 KiB |
| `home` | + document cache | 1.87 ms (-22 %) | 2.16 ms (-20 %) | 0.72 ms | 4 | 1304 KiB (-35 %) | 7.7 KiB |
| `listing` | `master` | 2.01 ms | 2.45 ms | 0.85 ms | 4 | 1904 KiB | 4.8 KiB |
| `listing` | this branch | 1.84 ms (-9 %) | 2.27 ms (-7 %) | 0.84 ms | 4 | 1297 KiB (-32 %) | 4.8 KiB |
| `listing` | + document cache | 1.53 ms (-24 %) | 1.95 ms (-20 %) | 0.83 ms | 4 | 1275 KiB (-33 %) | 4.8 KiB |
| `product` | `master` | 2.06 ms | 2.94 ms | 1.37 ms | 5 | 1946 KiB | 1.0 KiB |
| `product` | this branch | 1.90 ms (-8 %) | 2.76 ms (-6 %) | 1.35 ms | 5 | 1339 KiB (-31 %) | 1.0 KiB |
| `product` | + document cache | 1.50 ms (-27 %) | 2.28 ms (-22 %) | 1.32 ms | 5 | 1361 KiB (-30 %) | 1.0 KiB |
| `search` | `master` | 1.71 ms | 3.70 ms | 2.42 ms | 4 | 1857 KiB | 1.6 KiB |
| `search` | this branch | 1.54 ms (-10 %) | 3.53 ms (-5 %) | 2.41 ms | 4 | 1248 KiB (-33 %) | 1.6 KiB |
| `search` | + document cache | 1.28 ms (-25 %) | 3.27 ms (-12 %) | 2.40 ms | 4 | 1202 KiB (-35 %) | 1.6 KiB |
| `account` | `master` | 2.09 ms | 2.64 ms | 1.04 ms | 5 | 2157 KiB | 2.8 KiB |
| `account` | this branch | 1.93 ms (-8 %) | 2.46 ms (-7 %) | 1.02 ms | 5 | 1537 KiB (-29 %) | 2.8 KiB |
| `account` | + document cache | 1.68 ms (-20 %) | 2.19 ms (-17 %) | 0.99 ms | 5 | 1475 KiB (-32 %) | 2.8 KiB |
| `cart-add` | `master` | 1.50 ms | 1.79 ms | 0.69 ms | 6 | 1513 KiB | 0.5 KiB |
| `cart-add` | this branch | 1.37 ms (-9 %) | 1.65 ms (-8 %) | 0.67 ms | 6 | 911 KiB (-40 %) | 0.6 KiB |
| `cart-add` | + document cache | 1.11 ms (-26 %) | 1.38 ms (-23 %) | 0.66 ms | 6 | 902 KiB (-40 %) | 0.6 KiB |
| `checkout` | `master` | 1.71 ms | 2.35 ms | 0.98 ms | 8 | 1505 KiB | 0.3 KiB |
| `checkout` | this branch | 1.57 ms (-8 %) | 2.22 ms (-6 %) | 0.96 ms | 8 | 896 KiB (-40 %) | 0.3 KiB |
| `checkout` | + document cache | 1.34 ms (-21 %) | 1.95 ms (-17 %) | 0.95 ms | 8 | 888 KiB (-41 %) | 0.3 KiB |

Responses of the variants: identical for every scenario (25 requests per scenario, before anything was written).

Traffic mix (30 % listing, 25 % product, 15 % home, 10 % search, 10 % account, 5 % cart-add, 5 % checkout):

| variant | requests/s | latency p50 | p90 | p99 | failed requests |
|---|--:|--:|--:|--:|--:|
| `master` | 2251 | 7.0 ms | 8.2 ms | 9.6 ms | 0 of 135107 |
| this branch | 2469 (+10 %) | 6.3 ms (-9 %) | 7.5 ms | 8.7 ms (-9 %) | 0 of 147732 |
| + document cache | 2695 (+20 %) | 5.8 ms (-17 %) | 7.0 ms | 8.3 ms (-14 %) | 0 of 162652 |

24915 orders were placed during this run.

