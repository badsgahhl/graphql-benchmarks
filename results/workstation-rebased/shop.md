Shop scenarios: 8 FPM workers per variant, 200 x 3 sequential requests per scenario and variant, mix: `wrk -t2 -c16 -d20s`, 3 rounds, median.

## OPcache

| scenario | variant | CPU p50 | wall p50 | waiting for MariaDB + Memcached | round trips | peak heap | response |
|---|---|--:|--:|--:|--:|--:|--:|
| `home` | `master` | 3.01 ms | 3.43 ms | 0.95 ms | 4 | 2009 KiB | 7.7 KiB |
| `home` | this branch | 2.80 ms (-7 %) | 3.20 ms (-7 %) | 0.92 ms | 4 | 1419 KiB (-29 %) | 7.7 KiB |
| `home` | + document cache | 2.38 ms (-21 %) | 2.78 ms (-19 %) | 0.92 ms | 4 | 1324 KiB (-34 %) | 7.7 KiB |
| `listing` | `master` | 2.53 ms | 3.10 ms | 1.12 ms | 4 | 1908 KiB | 4.8 KiB |
| `listing` | this branch | 2.39 ms (-5 %) | 2.97 ms (-4 %) | 1.12 ms | 4 | 1319 KiB (-31 %) | 4.8 KiB |
| `listing` | + document cache | 1.98 ms (-22 %) | 2.55 ms (-18 %) | 1.11 ms | 4 | 1297 KiB (-32 %) | 4.8 KiB |
| `product` | `master` | 2.99 ms | 4.28 ms | 2.07 ms | 5 | 1950 KiB | 1.0 KiB |
| `product` | this branch | 2.79 ms (-7 %) | 4.10 ms (-4 %) | 2.08 ms | 5 | 1360 KiB (-30 %) | 1.0 KiB |
| `product` | + document cache | 2.21 ms (-26 %) | 3.47 ms (-19 %) | 1.99 ms | 5 | 1317 KiB (-32 %) | 1.0 KiB |
| `search` | `master` | 2.47 ms | 4.81 ms | 3.00 ms | 4 | 1858 KiB | 1.6 KiB |
| `search` | this branch | 2.21 ms (-10 %) | 4.47 ms (-7 %) | 2.88 ms | 4 | 1269 KiB (-32 %) | 1.6 KiB |
| `search` | + document cache | 1.92 ms (-22 %) | 4.18 ms (-13 %) | 2.89 ms | 4 | 1223 KiB (-34 %) | 1.6 KiB |
| `account` | `master` | 2.81 ms | 3.60 ms | 1.48 ms | 5 | 2161 KiB | 2.8 KiB |
| `account` | this branch | 2.59 ms (-8 %) | 3.36 ms (-6 %) | 1.45 ms | 5 | 1557 KiB (-28 %) | 2.8 KiB |
| `account` | + document cache | 2.27 ms (-19 %) | 3.04 ms (-15 %) | 1.41 ms | 5 | 1496 KiB (-31 %) | 2.8 KiB |
| `cart-add` | `master` | 1.95 ms | 2.32 ms | 0.92 ms | 6 | 1515 KiB | 0.5 KiB |
| `cart-add` | this branch | 1.71 ms (-12 %) | 2.09 ms (-10 %) | 0.86 ms | 6 | 920 KiB (-39 %) | 0.5 KiB |
| `cart-add` | + document cache | 1.40 ms (-28 %) | 1.77 ms (-24 %) | 0.85 ms | 6 | 853 KiB (-44 %) | 0.5 KiB |
| `checkout` | `master` | 2.59 ms | 3.63 ms | 1.56 ms | 8 | 1513 KiB | 0.3 KiB |
| `checkout` | this branch | 2.22 ms (-14 %) | 3.21 ms (-12 %) | 1.44 ms | 8 | 922 KiB (-39 %) | 0.3 KiB |
| `checkout` | + document cache | 1.90 ms (-26 %) | 2.82 ms (-22 %) | 1.36 ms | 8 | 913 KiB (-40 %) | 0.3 KiB |

Responses of the variants: identical for every scenario (25 requests per scenario, before anything was written).

Traffic mix (30 % listing, 25 % product, 15 % home, 10 % search, 10 % account, 5 % cart-add, 5 % checkout):

| variant | requests/s | latency p50 | p90 | p99 | failed requests |
|---|--:|--:|--:|--:|--:|
| `master` | 1696 | 9.1 ms | 11.7 ms | 16.0 ms | 0 of 99023 |
| this branch | 1913 (+13 %) | 8.1 ms (-11 %) | 10.1 ms | 13.1 ms (-18 %) | 0 of 115535 |
| + document cache | 2130 (+26 %) | 7.2 ms (-21 %) | 8.9 ms | 10.9 ms (-32 %) | 0 of 131723 |

20125 orders were placed during this run.

## OPcache + preload + JIT

| scenario | variant | CPU p50 | wall p50 | waiting for MariaDB + Memcached | round trips | peak heap | response |
|---|---|--:|--:|--:|--:|--:|--:|
| `home` | `master` | 2.56 ms | 2.94 ms | 0.89 ms | 4 | 1996 KiB | 7.7 KiB |
| `home` | this branch | 2.40 ms (-6 %) | 2.77 ms (-6 %) | 0.87 ms | 4 | 1400 KiB (-30 %) | 7.7 KiB |
| `home` | + document cache | 2.06 ms (-20 %) | 2.43 ms (-17 %) | 0.87 ms | 4 | 1306 KiB (-35 %) | 7.7 KiB |
| `listing` | `master` | 2.15 ms | 2.66 ms | 1.00 ms | 4 | 1895 KiB | 4.8 KiB |
| `listing` | this branch | 1.99 ms (-7 %) | 2.50 ms (-6 %) | 1.00 ms | 4 | 1300 KiB (-31 %) | 4.8 KiB |
| `listing` | + document cache | 1.65 ms (-23 %) | 2.14 ms (-20 %) | 0.95 ms | 4 | 1278 KiB (-33 %) | 4.8 KiB |
| `product` | `master` | 2.28 ms | 3.28 ms | 1.60 ms | 5 | 1937 KiB | 1.0 KiB |
| `product` | this branch | 2.13 ms (-6 %) | 3.13 ms (-5 %) | 1.58 ms | 5 | 1342 KiB (-31 %) | 1.0 KiB |
| `product` | + document cache | 1.72 ms (-25 %) | 2.68 ms (-18 %) | 1.56 ms | 5 | 1363 KiB (-30 %) | 1.0 KiB |
| `search` | `master` | 1.87 ms | 3.92 ms | 2.53 ms | 4 | 1846 KiB | 1.6 KiB |
| `search` | this branch | 1.74 ms (-7 %) | 3.77 ms (-4 %) | 2.53 ms | 4 | 1251 KiB (-32 %) | 1.6 KiB |
| `search` | + document cache | 1.45 ms (-22 %) | 3.49 ms (-11 %) | 2.51 ms | 4 | 1205 KiB (-35 %) | 1.6 KiB |
| `account` | `master` | 2.18 ms | 2.76 ms | 1.14 ms | 5 | 2149 KiB | 2.8 KiB |
| `account` | this branch | 2.02 ms (-7 %) | 2.61 ms (-6 %) | 1.12 ms | 5 | 1540 KiB (-28 %) | 2.8 KiB |
| `account` | + document cache | 1.81 ms (-17 %) | 2.39 ms (-13 %) | 1.11 ms | 5 | 1478 KiB (-31 %) | 2.8 KiB |
| `cart-add` | `master` | 1.57 ms | 1.89 ms | 0.76 ms | 6 | 1502 KiB | 0.5 KiB |
| `cart-add` | this branch | 1.42 ms (-9 %) | 1.73 ms (-8 %) | 0.74 ms | 6 | 900 KiB (-40 %) | 0.5 KiB |
| `cart-add` | + document cache | 1.19 ms (-24 %) | 1.49 ms (-21 %) | 0.72 ms | 6 | 904 KiB (-40 %) | 0.6 KiB |
| `checkout` | `master` | 1.76 ms | 2.44 ms | 1.01 ms | 8 | 1497 KiB | 0.3 KiB |
| `checkout` | this branch | 1.63 ms (-8 %) | 2.29 ms (-6 %) | 1.00 ms | 8 | 900 KiB (-40 %) | 0.3 KiB |
| `checkout` | + document cache | 1.42 ms (-20 %) | 2.08 ms (-15 %) | 1.00 ms | 8 | 891 KiB (-40 %) | 0.3 KiB |

Responses of the variants: identical for every scenario (25 requests per scenario, before anything was written).

Traffic mix (30 % listing, 25 % product, 15 % home, 10 % search, 10 % account, 5 % cart-add, 5 % checkout):

| variant | requests/s | latency p50 | p90 | p99 | failed requests |
|---|--:|--:|--:|--:|--:|
| `master` | 1989 | 7.8 ms | 9.6 ms | 12.0 ms | 0 of 121986 |
| this branch | 2193 (+10 %) | 7.1 ms (-9 %) | 8.6 ms | 10.6 ms (-11 %) | 0 of 128842 |
| + document cache | 2311 (+16 %) | 6.7 ms (-14 %) | 8.4 ms | 10.2 ms (-15 %) | 0 of 133030 |

21929 orders were placed during this run.

