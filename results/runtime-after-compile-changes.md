### Re-run with the compile-time changes: 300 filler types, FPM static 4 workers, opcache, no preload, no JIT

| Scenario | Variant | wall p50 (ms) | CPU p50 (ms) | peak heap (KiB) | req/s | lat p50 (ms) | lat p99 (ms) |
|---|---|--:|--:|--:|--:|--:|--:|
| noop | baseline | 0.58 | 0.57 | 565 | 3906 | 1.97 | 3.35 |
| noop | optimized | 0.48 (-17.0%) | 0.47 (-16.7%) | 493 (-12.7%) | 4178 (+7.0%) | 1.81 | 3.87 |
| noop | cached | 0.46 (-19.8%) | 0.46 (-19.5%) | 493 (-12.6%) | 5170 (+32.4%) | 1.47 | 2.90 |
| ping | baseline | 1.26 | 1.26 | 1628 | 2388 | 3.20 | 5.61 |
| ping | optimized | 1.05 (-16.9%) | 1.05 (-16.9%) | 1027 (-36.9%) | 2533 (+6.1%) | 3.04 | 5.44 |
| ping | cached | 0.89 (-29.7%) | 0.89 (-29.8%) | 956 (-41.3%) | 3057 (+28.0%) | 2.48 | 4.49 |
| product | baseline | 2.47 | 2.47 | 1782 | 1449 | 5.34 | 8.16 |
| product | optimized | 2.24 (-9.5%) | 2.23 (-9.6%) | 1240 (-30.4%) | 1510 (+4.2%) | 5.25 | 7.84 |
| product | cached | 1.60 (-35.1%) | 1.59 (-35.3%) | 1186 (-33.4%) | 1826 (+26.0%) | 4.24 | 6.69 |
| list | baseline | 9.04 | 9.01 | 2207 | 411 | 18.85 | 28.40 |
| list | optimized | 8.65 (-4.3%) | 8.62 (-4.4%) | 1629 (-26.2%) | 429 (+4.5%) | 18.12 | 26.31 |
| list | cached | 7.90 (-12.6%) | 7.88 (-12.5%) | 1617 (-26.7%) | 468 (+13.8%) | 16.92 | 24.56 |
| mutation | baseline | 1.48 | 1.47 | 1193 | 2133 | 3.60 | 5.85 |
| mutation | optimized | 1.31 (-11.1%) | 1.31 (-11.0%) | 741 (-37.9%) | 2147 (+0.7%) | 3.67 | 5.76 |
| mutation | cached | 0.96 (-34.7%) | 0.96 (-34.6%) | 690 (-42.2%) | 2839 (+33.1%) | 2.67 | 4.91 |

Metrics pass: 3 rounds of 300 sequential requests per scenario and variant. Load pass: wrk, 6 s per round
(shorter than the 8 s of the first run, req/s are noisier). Raw data in the .json next to this file.
