round 1 noop      | baseline: cpu=   543us mem=   559KiB rps=  5075 | optimized: cpu=   468us mem=   485KiB rps=  5846 | cached: cpu=   468us mem=   485KiB rps=  6135
round 1 ping      | baseline: cpu=  1156us mem=  1607KiB rps=  2573 | optimized: cpu=   964us mem=  1006KiB rps=  2943 | cached: cpu=   772us mem=   935KiB rps=  3344
round 1 product   | baseline: cpu=  2053us mem=  1758KiB rps=  1508 | optimized: cpu=  1886us mem=  1178KiB rps=  1501 | cached: cpu=  1254us mem=  1161KiB rps=  2020
round 1 list      | baseline: cpu=  8886us mem=  2183KiB rps=   415 | optimized: cpu=  8388us mem=  1604KiB rps=   455 | cached: cpu=  7730us mem=  1592KiB rps=   488
round 1 mutation  | baseline: cpu=  1446us mem=  1171KiB rps=  2378 | optimized: cpu=  1242us mem=   718KiB rps=  2651 | cached: cpu=   860us mem=   659KiB rps=  3372
round 2 noop      | baseline: cpu=   488us mem=   559KiB rps=  5042 | optimized: cpu=   417us mem=   485KiB rps=  5372 | cached: cpu=   412us mem=   485KiB rps=  5444
round 2 ping      | baseline: cpu=  1294us mem=  1607KiB rps=  2244 | optimized: cpu=  1090us mem=  1006KiB rps=  2700 | cached: cpu=   884us mem=   935KiB rps=  2978
round 2 product   | baseline: cpu=  2215us mem=  1758KiB rps=  1473 | optimized: cpu=  2020us mem=  1178KiB rps=  1558 | cached: cpu=  1376us mem=  1161KiB rps=  1980
round 2 list      | baseline: cpu=  8822us mem=  2183KiB rps=   431 | optimized: cpu=  8316us mem=  1604KiB rps=   455 | cached: cpu=  7678us mem=  1592KiB rps=   475
round 2 mutation  | baseline: cpu=  1476us mem=  1171KiB rps=  2260 | optimized: cpu=  1251us mem=   718KiB rps=  2407 | cached: cpu=   877us mem=   659KiB rps=  2993

### Run with Symfony OPcache preloading (config/preload.php), no JIT

| Scenario | Variant | wall p50 (ms) | CPU p50 (ms) | peak heap (KiB) | req/s | lat p50 (ms) | lat p99 (ms) |
|---|---|--:|--:|--:|--:|--:|--:|
| noop | baseline | 0.49 | 0.49 | 559 | 5059 | 1.52 | 2.73 |
| noop | optimized | 0.42 (-14.5%) | 0.42 (-14.5%) | 485 (-13.3%) | 5609 (+10.9%) | 1.37 | 2.44 |
| noop | cached | 0.41 (-15.5%) | 0.41 (-15.5%) | 485 (-13.3%) | 5789 (+14.4%) | 1.33 | 2.45 |
| ping | baseline | 1.30 | 1.29 | 1607 | 2409 | 3.24 | 5.17 |
| ping | optimized | 1.10 (-16.0%) | 1.09 (-15.8%) | 1006 (-37.4%) | 2822 (+17.2%) | 2.78 | 4.38 |
| ping | cached | 0.89 (-31.4%) | 0.88 (-31.7%) | 935 (-41.8%) | 3161 (+31.2%) | 2.43 | 3.94 |
| product | baseline | 2.22 | 2.21 | 1758 | 1491 | 5.28 | 8.50 |
| product | optimized | 2.03 (-8.9%) | 2.02 (-8.8%) | 1178 (-33.0%) | 1529 (+2.6%) | 5.04 | 8.58 |
| product | cached | 1.38 (-37.9%) | 1.38 (-37.9%) | 1161 (-34.0%) | 2000 (+34.2%) | 3.83 | 6.40 |
| list | baseline | 8.84 | 8.82 | 2183 | 423 | 18.55 | 26.52 |
| list | optimized | 8.33 (-5.8%) | 8.32 (-5.7%) | 1604 (-26.5%) | 455 (+7.5%) | 17.34 | 24.14 |
| list | cached | 7.69 (-13.0%) | 7.68 (-13.0%) | 1592 (-27.1%) | 482 (+13.8%) | 16.33 | 22.41 |
| mutation | baseline | 1.48 | 1.48 | 1171 | 2319 | 3.33 | 5.14 |
| mutation | optimized | 1.26 (-15.1%) | 1.25 (-15.2%) | 718 (-38.7%) | 2529 (+9.1%) | 3.08 | 4.98 |
| mutation | cached | 0.88 (-40.4%) | 0.88 (-40.6%) | 659 (-43.8%) | 3183 (+37.2%) | 2.44 | 4.06 |
