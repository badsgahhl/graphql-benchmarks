Shop scenarios: 8 FPM workers per variant, 200 x 3 sequential requests per scenario and variant, mix: `wrk -t2 -c16 -d20s`, 3 rounds, median.

## OPcache

| scenario | variant | CPU p50 | wall p50 | waiting for MariaDB + Memcached | round trips | peak heap | response |
|---|---|--:|--:|--:|--:|--:|--:|
| `home` | `master` | 4.17 ms | 4.65 ms | 1.10 ms | 4 | 2019 KiB | 7.7 KiB |
| `home` | this branch | 3.85 ms (-8 %) | 4.36 ms (-6 %) | 1.09 ms | 4 | 1415 KiB (-30 %) | 7.7 KiB |
| `home` | + document cache | 3.23 ms (-23 %) | 3.70 ms (-21 %) | 1.10 ms | 4 | 1322 KiB (-35 %) | 7.7 KiB |
| `listing` | `master` | 3.53 ms | 4.28 ms | 1.38 ms | 4 | 1920 KiB | 4.8 KiB |
| `listing` | this branch | 3.21 ms (-9 %) | 3.94 ms (-8 %) | 1.35 ms | 4 | 1316 KiB (-31 %) | 4.8 KiB |
| `listing` | + document cache | 2.68 ms (-24 %) | 3.41 ms (-20 %) | 1.37 ms | 4 | 1294 KiB (-33 %) | 4.8 KiB |
| `product` | `master` | 3.53 ms | 5.01 ms | 2.14 ms | 5 | 1961 KiB | 1.0 KiB |
| `product` | this branch | 3.24 ms (-8 %) | 4.74 ms (-6 %) | 2.15 ms | 5 | 1357 KiB (-31 %) | 1.0 KiB |
| `product` | + document cache | 2.51 ms (-29 %) | 3.97 ms (-21 %) | 2.17 ms | 5 | 1315 KiB (-33 %) | 1.0 KiB |
| `search` | `master` | 3.02 ms | 5.72 ms | 3.35 ms | 4 | 1871 KiB | 1.6 KiB |
| `search` | this branch | 2.75 ms (-9 %) | 5.46 ms (-5 %) | 3.36 ms | 4 | 1267 KiB (-32 %) | 1.6 KiB |
| `search` | + document cache | 2.25 ms (-26 %) | 4.94 ms (-14 %) | 3.36 ms | 4 | 1221 KiB (-35 %) | 1.6 KiB |
| `account` | `master` | 3.56 ms | 4.36 ms | 1.51 ms | 5 | 2171 KiB | 2.8 KiB |
| `account` | this branch | 3.26 ms (-8 %) | 4.07 ms (-7 %) | 1.49 ms | 5 | 1554 KiB (-28 %) | 2.8 KiB |
| `account` | + document cache | 2.83 ms (-21 %) | 3.63 ms (-17 %) | 1.52 ms | 5 | 1493 KiB (-31 %) | 2.8 KiB |
| `cart-add` | `master` | 2.65 ms | 3.12 ms | 1.07 ms | 6 | 1516 KiB | 0.4 KiB |
| `cart-add` | this branch | 2.36 ms (-11 %) | 2.84 ms (-9 %) | 1.06 ms | 6 | 905 KiB (-40 %) | 0.4 KiB |
| `cart-add` | + document cache | 1.92 ms (-28 %) | 2.37 ms (-24 %) | 1.05 ms | 6 | 837 KiB (-45 %) | 0.4 KiB |
| `checkout` | `master` | 2.90 ms | 3.82 ms | 1.35 ms | 8 | 1523 KiB | 0.3 KiB |
| `checkout` | this branch | 2.57 ms (-11 %) | 3.46 ms (-9 %) | 1.32 ms | 8 | 918 KiB (-40 %) | 0.3 KiB |
| `checkout` | + document cache | 2.13 ms (-26 %) | 3.01 ms (-21 %) | 1.31 ms | 8 | 903 KiB (-41 %) | 0.3 KiB |

Responses of the variants: identical for every scenario (25 requests per scenario, before anything was written).

Traffic mix (30 % listing, 25 % product, 15 % home, 10 % search, 10 % account, 5 % cart-add, 5 % checkout):

| variant | requests/s | latency p50 | p90 | p99 | failed requests |
|---|--:|--:|--:|--:|--:|
| `master` | 728 | 21.7 ms | 27.0 ms | 32.9 ms | 0 of 43573 |
| this branch | 784 (+8 %) | 20.0 ms (-8 %) | 25.0 ms | 31.3 ms (-5 %) | 0 of 47457 |
| + document cache | 840 (+15 %) | 18.6 ms (-14 %) | 23.6 ms | 29.7 ms (-10 %) | 0 of 52240 |

10038 orders were placed during this run.

## OPcache + preload + JIT

| scenario | variant | CPU p50 | wall p50 | waiting for MariaDB + Memcached | round trips | peak heap | response |
|---|---|--:|--:|--:|--:|--:|--:|
| `home` | `master` | 3.41 ms | 3.88 ms | 1.01 ms | 4 | 2003 KiB | 7.7 KiB |
| `home` | this branch | 3.21 ms (-6 %) | 3.67 ms (-5 %) | 1.01 ms | 4 | 1396 KiB (-30 %) | 7.7 KiB |
| `home` | + document cache | 2.72 ms (-20 %) | 3.18 ms (-18 %) | 1.03 ms | 4 | 1304 KiB (-35 %) | 7.7 KiB |
| `listing` | `master` | 2.83 ms | 3.44 ms | 1.15 ms | 4 | 1904 KiB | 4.8 KiB |
| `listing` | this branch | 2.61 ms (-8 %) | 3.23 ms (-6 %) | 1.15 ms | 4 | 1297 KiB (-32 %) | 4.8 KiB |
| `listing` | + document cache | 2.11 ms (-26 %) | 2.71 ms (-21 %) | 1.14 ms | 4 | 1275 KiB (-33 %) | 4.8 KiB |
| `product` | `master` | 2.92 ms | 4.17 ms | 1.86 ms | 5 | 1946 KiB | 1.0 KiB |
| `product` | this branch | 2.70 ms (-8 %) | 3.94 ms (-6 %) | 1.81 ms | 5 | 1339 KiB (-31 %) | 1.0 KiB |
| `product` | + document cache | 2.13 ms (-27 %) | 3.36 ms (-20 %) | 1.83 ms | 5 | 1361 KiB (-30 %) | 1.0 KiB |
| `search` | `master` | 2.52 ms | 5.08 ms | 3.14 ms | 4 | 1857 KiB | 1.6 KiB |
| `search` | this branch | 2.29 ms (-9 %) | 4.88 ms (-4 %) | 3.15 ms | 4 | 1248 KiB (-33 %) | 1.6 KiB |
| `search` | + document cache | 1.86 ms (-26 %) | 4.46 ms (-12 %) | 3.16 ms | 4 | 1202 KiB (-35 %) | 1.6 KiB |
| `account` | `master` | 2.92 ms | 3.62 ms | 1.29 ms | 5 | 2157 KiB | 2.8 KiB |
| `account` | this branch | 2.71 ms (-7 %) | 3.43 ms (-5 %) | 1.32 ms | 5 | 1537 KiB (-29 %) | 2.8 KiB |
| `account` | + document cache | 2.35 ms (-20 %) | 3.05 ms (-16 %) | 1.33 ms | 5 | 1475 KiB (-32 %) | 2.8 KiB |
| `cart-add` | `master` | 2.19 ms | 2.58 ms | 0.92 ms | 6 | 1499 KiB | 0.4 KiB |
| `cart-add` | this branch | 1.97 ms (-10 %) | 2.37 ms (-8 %) | 0.90 ms | 6 | 884 KiB (-41 %) | 0.4 KiB |
| `cart-add` | + document cache | 1.60 ms (-27 %) | 2.00 ms (-23 %) | 0.92 ms | 6 | 876 KiB (-42 %) | 0.4 KiB |
| `checkout` | `master` | 2.41 ms | 3.19 ms | 1.17 ms | 8 | 1505 KiB | 0.3 KiB |
| `checkout` | this branch | 2.16 ms (-10 %) | 2.90 ms (-9 %) | 1.13 ms | 8 | 896 KiB (-40 %) | 0.3 KiB |
| `checkout` | + document cache | 1.81 ms (-25 %) | 2.58 ms (-19 %) | 1.15 ms | 8 | 888 KiB (-41 %) | 0.3 KiB |

Responses of the variants: identical for every scenario (25 requests per scenario, before anything was written).

Traffic mix (30 % listing, 25 % product, 15 % home, 10 % search, 10 % account, 5 % cart-add, 5 % checkout):

| variant | requests/s | latency p50 | p90 | p99 | failed requests |
|---|--:|--:|--:|--:|--:|
| `master` | 861 | 18.2 ms | 23.0 ms | 28.6 ms | 0 of 51914 |
| this branch | 927 (+8 %) | 16.9 ms (-7 %) | 21.4 ms | 26.8 ms (-6 %) | 0 of 55508 |
| + document cache | 1038 (+21 %) | 15.1 ms (-17 %) | 19.2 ms | 24.2 ms (-15 %) | 0 of 61291 |

11297 orders were placed during this run.

