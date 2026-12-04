Scenario `attr-entity`, schema attribute, OPcache on, preload, median of 3 fresh containers.

| mode | variant | first request: wall | CPU | peak heap | slowest of requests 2-8: wall | peak heap | warm: wall | peak heap |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| cold-container | baseline | 9461 ms | 9346 ms | 139.3 MiB | 262.2 ms | 82.9 MiB | 10.52 ms | 15.00 MiB |
| cold-container | optimized | 1863 ms (-80 %) | 1841 ms (-80 %) | 57.8 MiB (-58 %) | 75.5 ms (-71 %) | 32.8 MiB (-60 %) | 6.25 ms (-41 %) | 10.36 MiB (-31 %) |
| cold-container | cached | 1897 ms (-80 %) | 1893 ms (-80 %) | 57.9 MiB (-58 %) | 76.5 ms (-71 %) | 32.8 MiB (-60 %) | 5.67 ms (-46 %) | 10.31 MiB (-31 %) |
| cold-requests | baseline | 159 ms | 158 ms | 32.1 MiB | 23.7 ms | 15.0 MiB | 8.08 ms | 14.98 MiB |
| cold-requests | optimized | 151 ms (-5 %) | 150 ms (-5 %) | 29.0 MiB (-10 %) | 13.0 ms (-45 %) | 10.3 MiB (-31 %) | 4.87 ms (-40 %) | 10.28 MiB (-31 %) |
| cold-requests | cached | 158 ms (-1 %) | 156 ms (-1 %) | 29.0 MiB (-10 %) | 13.8 ms (-42 %) | 10.3 MiB (-31 %) | 4.01 ms (-50 %) | 10.23 MiB (-32 %) |
