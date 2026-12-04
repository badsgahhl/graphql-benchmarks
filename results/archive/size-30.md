round 1 noop      | baseline: cpu=   512us mem=   565KiB | optimized: cpu=   454us mem=   493KiB | cached: cpu=   442us mem=   493KiB
round 1 ping      | baseline: cpu=  1062us mem=   978KiB | optimized: cpu=   983us mem=   812KiB | cached: cpu=   817us mem=   741KiB
round 1 product   | baseline: cpu=  1950us mem=  1142KiB | optimized: cpu=  1880us mem=  1028KiB | cached: cpu=  1286us mem=   963KiB
round 2 noop      | baseline: cpu=   490us mem=   565KiB | optimized: cpu=   436us mem=   493KiB | cached: cpu=   428us mem=   493KiB
round 2 ping      | baseline: cpu=  1052us mem=   978KiB | optimized: cpu=   972us mem=   812KiB | cached: cpu=   810us mem=   741KiB
round 2 product   | baseline: cpu=  1954us mem=  1142KiB | optimized: cpu=  1882us mem=  1028KiB | cached: cpu=  1287us mem=   963KiB

### Schema size: 30 filler types (metrics pass only)

| Scenario | Variant | wall p50 (ms) | CPU p50 (ms) | peak heap (KiB) | req/s | lat p50 (ms) | lat p99 (ms) |
|---|---|--:|--:|--:|--:|--:|--:|
| noop | baseline | 0.49 | 0.49 | 565 | - | nan | nan |
| noop | optimized | 0.44 (-10.8%) | 0.44 (-11.0%) | 493 (-12.7%) | - | nan | nan |
| noop | cached | 0.43 (-12.4%) | 0.43 (-12.7%) | 493 (-12.6%) | - | nan | nan |
| ping | baseline | 1.06 | 1.05 | 978 | - | nan | nan |
| ping | optimized | 0.97 (-7.7%) | 0.97 (-7.7%) | 812 (-17.0%) | - | nan | nan |
| ping | cached | 0.81 (-22.9%) | 0.81 (-23.0%) | 741 (-24.2%) | - | nan | nan |
| product | baseline | 1.96 | 1.95 | 1142 | - | nan | nan |
| product | optimized | 1.89 (-3.6%) | 1.88 (-3.7%) | 1028 (-10.0%) | - | nan | nan |
| product | cached | 1.29 (-34.0%) | 1.29 (-34.1%) | 963 (-15.6%) | - | nan | nan |
