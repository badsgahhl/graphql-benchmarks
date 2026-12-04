round 1 noop      | baseline: cpu=   546us mem=   560KiB rps=  4394 | optimized: cpu=   456us mem=   485KiB rps=  5456 | cached: cpu=   466us mem=   485KiB rps=  5486
round 1 ping      | baseline: cpu=  1108us mem=  1614KiB rps=  2646 | optimized: cpu=   927us mem=  1008KiB rps=  2922 | cached: cpu=   738us mem=   938KiB rps=  3038
round 1 product   | baseline: cpu=  2226us mem=  1765KiB rps=  1451 | optimized: cpu=  1984us mem=  1218KiB rps=  1632 | cached: cpu=  1440us mem=  1164KiB rps=  2125
round 1 list      | baseline: cpu=  6990us mem=  2189KiB rps=   519 | optimized: cpu=  6673us mem=  1606KiB rps=   550 | cached: cpu=  6108us mem=  1594KiB rps=   589
round 1 mutation  | baseline: cpu=  1578us mem=  1175KiB rps=  2093 | optimized: cpu=  1400us mem=   720KiB rps=  2276 | cached: cpu=  1044us mem=   668KiB rps=  3006
round 2 noop      | baseline: cpu=   522us mem=   560KiB rps=  4563 | optimized: cpu=   430us mem=   485KiB rps=  5261 | cached: cpu=   445us mem=   485KiB rps=  5299
round 2 ping      | baseline: cpu=  1114us mem=  1614KiB rps=  2550 | optimized: cpu=   938us mem=  1008KiB rps=  3001 | cached: cpu=   747us mem=   938KiB rps=  3447
round 2 product   | baseline: cpu=  2080us mem=  1765KiB rps=  1600 | optimized: cpu=  1839us mem=  1218KiB rps=  1866 | cached: cpu=  1340us mem=  1164KiB rps=  2351
round 2 list      | baseline: cpu=  6902us mem=  2189KiB rps=   557 | optimized: cpu=  6582us mem=  1606KiB rps=   570 | cached: cpu=  5998us mem=  1594KiB rps=   626
round 2 mutation  | baseline: cpu=  1456us mem=  1175KiB rps=  2258 | optimized: cpu=  1290us mem=   720KiB rps=  2605 | cached: cpu=   930us mem=   668KiB rps=  3425

### Run with OPcache preloading + tracing JIT (128M buffer)

| Scenario | Variant | wall p50 (ms) | CPU p50 (ms) | peak heap (KiB) | req/s | lat p50 (ms) | lat p99 (ms) |
|---|---|--:|--:|--:|--:|--:|--:|
| noop | baseline | 0.53 | 0.52 | 560 | 4479 | 1.70 | 5.36 |
| noop | optimized | 0.43 (-17.7%) | 0.43 (-17.6%) | 485 (-13.3%) | 5359 (+19.7%) | 1.43 | 2.52 |
| noop | cached | 0.45 (-14.7%) | 0.45 (-14.8%) | 485 (-13.3%) | 5393 (+20.4%) | 1.42 | 2.53 |
| ping | baseline | 1.12 | 1.11 | 1614 | 2598 | 2.95 | 4.77 |
| ping | optimized | 0.94 (-15.7%) | 0.94 (-15.8%) | 1008 (-37.5%) | 2962 (+14.0%) | 2.59 | 4.22 |
| ping | cached | 0.75 (-32.9%) | 0.75 (-32.9%) | 938 (-41.9%) | 3242 (+24.8%) | 2.38 | 4.08 |
| product | baseline | 2.09 | 2.08 | 1765 | 1526 | 5.11 | 8.25 |
| product | optimized | 1.85 (-11.4%) | 1.84 (-11.6%) | 1218 (-31.0%) | 1749 (+14.6%) | 4.46 | 7.28 |
| product | cached | 1.34 (-35.6%) | 1.34 (-35.6%) | 1164 (-34.1%) | 2238 (+46.7%) | 3.47 | 5.53 |
| list | baseline | 6.91 | 6.90 | 2189 | 538 | 14.68 | 20.16 |
| list | optimized | 6.59 (-4.7%) | 6.58 (-4.6%) | 1606 (-26.6%) | 560 (+4.0%) | 14.06 | 19.16 |
| list | cached | 6.01 (-13.1%) | 6.00 (-13.1%) | 1594 (-27.2%) | 607 (+12.8%) | 12.91 | 18.48 |
| mutation | baseline | 1.46 | 1.46 | 1175 | 2175 | 3.56 | 5.79 |
| mutation | optimized | 1.29 (-11.5%) | 1.29 (-11.5%) | 720 (-38.8%) | 2441 (+12.2%) | 3.21 | 4.96 |
| mutation | cached | 0.94 (-36.0%) | 0.93 (-36.1%) | 668 (-43.1%) | 3215 (+47.8%) | 2.43 | 3.83 |
