Scenario `product`, schema yaml, OPcache on, median of 3 fresh containers.

| mode | variant | first request: wall | CPU | peak heap | slowest of requests 2-8: wall | peak heap | warm: wall | peak heap |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| cold-container | baseline | 612 ms | 606 ms | 20.4 MiB | 21.9 ms | 11.6 MiB | 2.61 ms | 1.74 MiB |
| cold-container | optimized | 570 ms (-7 %) | 546 ms (-10 %) | 12.4 MiB (-40 %) | 9.4 ms (-57 %) | 2.7 MiB (-77 %) | 2.31 ms (-12 %) | 1.22 MiB (-30 %) |
| cold-container | cached | 597 ms (-3 %) | 573 ms (-6 %) | 12.4 MiB (-39 %) | 9.9 ms (-55 %) | 2.8 MiB (-76 %) | 1.71 ms (-35 %) | 1.16 MiB (-33 %) |
| cold-requests | baseline | 110 ms | 110 ms | 12.0 MiB | 5.2 ms | 1.7 MiB | 2.54 ms | 1.74 MiB |
| cold-requests | optimized | 90 ms (-19 %) | 89 ms (-19 %) | 3.0 MiB (-75 %) | 4.4 ms (-16 %) | 1.2 MiB (-30 %) | 2.27 ms (-10 %) | 1.22 MiB (-30 %) |
| cold-requests | cached | 86 ms (-22 %) | 86 ms (-21 %) | 3.0 MiB (-75 %) | 5.0 ms (-4 %) | 1.3 MiB (-27 %) | 1.62 ms (-36 %) | 1.16 MiB (-33 %) |
