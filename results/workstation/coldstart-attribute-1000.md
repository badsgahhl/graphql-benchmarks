Scenario `attr-entity`, schema attribute, OPcache on, median of 3 fresh containers.

| mode | variant | first request: wall | CPU | peak heap | slowest of requests 2-8: wall | peak heap | warm: wall | peak heap |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| cold-container | baseline | 6719 ms | 6717 ms | 139.3 MiB | 115.3 ms | 82.9 MiB | 4.98 ms | 15.00 MiB |
| cold-container | optimized | 1284 ms (-81 %) | 1284 ms (-81 %) | 55.7 MiB (-60 %) | 45.2 ms (-61 %) | 32.8 MiB (-60 %) | 3.32 ms (-33 %) | 10.36 MiB (-31 %) |
| cold-container | cached | 1291 ms (-81 %) | 1290 ms (-81 %) | 55.8 MiB (-60 %) | 43.7 ms (-62 %) | 32.8 MiB (-60 %) | 2.94 ms (-41 %) | 10.31 MiB (-31 %) |
| cold-requests | baseline | 269 ms | 269 ms | 83.7 MiB | 10.5 ms | 15.0 MiB | 4.88 ms | 15.00 MiB |
| cold-requests | optimized | 147 ms (-45 %) | 147 ms (-45 %) | 30.2 MiB (-64 %) | 7.3 ms (-30 %) | 10.4 MiB (-31 %) | 3.25 ms (-33 %) | 10.36 MiB (-31 %) |
| cold-requests | cached | 145 ms (-46 %) | 145 ms (-46 %) | 30.2 MiB (-64 %) | 6.8 ms (-35 %) | 10.4 MiB (-31 %) | 2.92 ms (-40 %) | 10.31 MiB (-31 %) |
