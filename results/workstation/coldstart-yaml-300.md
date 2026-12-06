Scenario `product`, schema yaml, OPcache on, median of 3 fresh containers.

| mode | variant | first request: wall | CPU | peak heap | slowest of requests 2-8: wall | peak heap | warm: wall | peak heap |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| cold-container | baseline | 377 ms | 377 ms | 20.4 MiB | 13.7 ms | 11.6 MiB | 1.56 ms | 1.74 MiB |
| cold-container | optimized | 324 ms (-14 %) | 324 ms (-14 %) | 12.4 MiB (-40 %) | 5.5 ms (-60 %) | 2.7 MiB (-77 %) | 1.41 ms (-10 %) | 1.22 MiB (-30 %) |
| cold-container | cached | 327 ms (-13 %) | 327 ms (-13 %) | 12.4 MiB (-39 %) | 6.0 ms (-56 %) | 2.8 MiB (-76 %) | 0.97 ms (-38 %) | 1.16 MiB (-33 %) |
| cold-requests | baseline | 77 ms | 77 ms | 12.0 MiB | 2.7 ms | 1.7 MiB | 1.55 ms | 1.74 MiB |
| cold-requests | optimized | 63 ms (-18 %) | 63 ms (-18 %) | 3.0 MiB (-75 %) | 2.4 ms (-12 %) | 1.2 MiB (-30 %) | 1.42 ms (-8 %) | 1.22 MiB (-30 %) |
| cold-requests | cached | 63 ms (-18 %) | 63 ms (-18 %) | 3.0 MiB (-75 %) | 2.5 ms (-8 %) | 1.3 MiB (-27 %) | 0.98 ms (-37 %) | 1.16 MiB (-33 %) |
