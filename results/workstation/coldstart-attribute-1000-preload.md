Scenario `attr-entity`, schema attribute, OPcache on, preload, median of 3 fresh containers.

| mode | variant | first request: wall | CPU | peak heap | slowest of requests 2-8: wall | peak heap | warm: wall | peak heap |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| cold-container | baseline | 6697 ms | 6696 ms | 139.3 MiB | 142.6 ms | 82.9 MiB | 4.97 ms | 15.00 MiB |
| cold-container | optimized | 1280 ms (-81 %) | 1279 ms (-81 %) | 55.7 MiB (-60 %) | 44.1 ms (-69 %) | 32.8 MiB (-60 %) | 3.38 ms (-32 %) | 10.36 MiB (-31 %) |
| cold-container | cached | 1288 ms (-81 %) | 1287 ms (-81 %) | 55.8 MiB (-60 %) | 46.4 ms (-67 %) | 32.8 MiB (-60 %) | 2.94 ms (-41 %) | 10.31 MiB (-31 %) |
| cold-requests | baseline | 104 ms | 101 ms | 32.1 MiB | 10.6 ms | 15.0 MiB | 4.58 ms | 14.98 MiB |
| cold-requests | optimized | 96 ms (-8 %) | 96 ms (-5 %) | 29.0 MiB (-10 %) | 7.5 ms (-29 %) | 10.3 MiB (-31 %) | 3.24 ms (-29 %) | 10.28 MiB (-31 %) |
| cold-requests | cached | 98 ms (-6 %) | 98 ms (-4 %) | 29.0 MiB (-10 %) | 7.0 ms (-35 %) | 10.3 MiB (-31 %) | 2.83 ms (-38 %) | 10.23 MiB (-32 %) |
