round 1 noop      | baseline: cpu=   640us mem=   565KiB rps=  3993 | optimized: cpu=   586us mem=   493KiB rps=  5016 | cached: cpu=   562us mem=   493KiB rps=  5194
round 1 ping      | baseline: cpu=  1256us mem=  1628KiB rps=  2386 | optimized: cpu=  1065us mem=  1025KiB rps=  2811 | cached: cpu=   864us mem=   954KiB rps=  3172
round 1 product   | baseline: cpu=  2256us mem=  1782KiB rps=  1544 | optimized: cpu=  2058us mem=  1249KiB rps=  1636 | cached: cpu=  1398us mem=  1184KiB rps=  2197
round 1 list      | baseline: cpu=  9579us mem=  2207KiB rps=   386 | optimized: cpu=  9098us mem=  1627KiB rps=   416 | cached: cpu=  8469us mem=  1615KiB rps=   434
round 1 mutation  | baseline: cpu=  1842us mem=  1193KiB rps=  1762 | optimized: cpu=  1658us mem=   740KiB rps=  1967 | cached: cpu=  1226us mem=   689KiB rps=  2833
round 2 noop      | baseline: cpu=   641us mem=   565KiB rps=  3988 | optimized: cpu=   586us mem=   493KiB rps=  4527 | cached: cpu=   570us mem=   493KiB rps=  4595
round 2 ping      | baseline: cpu=  1446us mem=  1628KiB rps=  1976 | optimized: cpu=  1230us mem=  1025KiB rps=  2338 | cached: cpu=   996us mem=   954KiB rps=  2674
round 2 product   | baseline: cpu=  2252us mem=  1782KiB rps=  1549 | optimized: cpu=  2100us mem=  1249KiB rps=  1662 | cached: cpu=  1409us mem=  1184KiB rps=  2218
round 2 list      | baseline: cpu=  9420us mem=  2207KiB rps=   418 | optimized: cpu=  8933us mem=  1627KiB rps=   421 | cached: cpu=  8280us mem=  1615KiB rps=   456
round 2 mutation  | baseline: cpu=  1716us mem=  1193KiB rps=  2203 | optimized: cpu=  1560us mem=   740KiB rps=  2373 | cached: cpu=  1121us mem=   689KiB rps=  2983
round 3 noop      | baseline: cpu=   608us mem=   565KiB rps=  4209 | optimized: cpu=   548us mem=   493KiB rps=  4712 | cached: cpu=   532us mem=   493KiB rps=  4503
round 3 ping      | baseline: cpu=  1506us mem=  1628KiB rps=  1936 | optimized: cpu=  1282us mem=  1025KiB rps=  2250 | cached: cpu=  1036us mem=   954KiB rps=  2662
round 3 product   | baseline: cpu=  2318us mem=  1782KiB rps=  1350 | optimized: cpu=  2158us mem=  1249KiB rps=  1540 | cached: cpu=  1450us mem=  1184KiB rps=  2197
round 3 list      | baseline: cpu=  9308us mem=  2207KiB rps=   400 | optimized: cpu=  8838us mem=  1627KiB rps=   410 | cached: cpu=  8168us mem=  1615KiB rps=   456
round 3 mutation  | baseline: cpu=  1676us mem=  1193KiB rps=  1819 | optimized: cpu=  1552us mem=   740KiB rps=  2010 | cached: cpu=  1107us mem=   689KiB rps=  2889

### Full run: 300 filler types, FPM static 4 workers, opcache, no preload, no JIT

| Scenario | Variant | wall p50 (ms) | CPU p50 (ms) | peak heap (KiB) | req/s | lat p50 (ms) | lat p99 (ms) |
|---|---|--:|--:|--:|--:|--:|--:|
| noop | baseline | 0.61 | 0.61 | 565 | 3993 | 1.91 | 3.28 |
| noop | optimized | 0.55 (-9.7%) | 0.55 (-9.8%) | 493 (-12.7%) | 4712 (+18.0%) | 1.63 | 2.81 |
| noop | cached | 0.54 (-12.4%) | 0.53 (-12.6%) | 493 (-12.6%) | 4595 (+15.1%) | 1.66 | 3.15 |
| ping | baseline | 1.51 | 1.51 | 1628 | 1976 | 3.95 | 6.14 |
| ping | optimized | 1.29 (-14.9%) | 1.28 (-14.8%) | 1025 (-37.0%) | 2338 (+18.3%) | 3.35 | 5.42 |
| ping | cached | 1.04 (-31.2%) | 1.04 (-31.2%) | 954 (-41.4%) | 2674 (+35.3%) | 2.93 | 4.54 |
| product | baseline | 2.33 | 2.32 | 1782 | 1544 | 5.07 | 7.59 |
| product | optimized | 2.18 (-6.6%) | 2.16 (-6.9%) | 1249 (-29.9%) | 1636 (+5.9%) | 4.69 | 7.34 |
| product | cached | 1.46 (-37.4%) | 1.45 (-37.4%) | 1184 (-33.5%) | 2197 (+42.3%) | 3.48 | 5.56 |
| list | baseline | 9.34 | 9.31 | 2207 | 400 | 19.46 | 29.99 |
| list | optimized | 8.87 (-5.0%) | 8.84 (-5.0%) | 1627 (-26.3%) | 416 (+4.0%) | 18.80 | 27.59 |
| list | cached | 8.19 (-12.3%) | 8.17 (-12.2%) | 1615 (-26.8%) | 456 (+14.0%) | 17.17 | 25.71 |
| mutation | baseline | 1.68 | 1.68 | 1193 | 1819 | 4.25 | 7.98 |
| mutation | optimized | 1.56 (-7.3%) | 1.55 (-7.4%) | 740 (-38.0%) | 2010 (+10.5%) | 3.88 | 6.35 |
| mutation | cached | 1.11 (-33.9%) | 1.11 (-33.9%) | 689 (-42.2%) | 2889 (+58.8%) | 2.65 | 4.36 |
