Scenario `attr-entity`, schema attribute, OPcache on, median of 3 fresh containers.

| mode | variant | first request: wall | CPU | peak heap | slowest of requests 2-8: wall | peak heap | warm: wall | peak heap |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| cold-container | baseline | 9607 ms | 9543 ms | 139.3 MiB | 329.0 ms | 82.9 MiB | 10.55 ms | 15.00 MiB |
| cold-container | optimized | 1944 ms (-80 %) | 1900 ms (-80 %) | 57.8 MiB (-58 %) | 80.9 ms (-75 %) | 32.8 MiB (-60 %) | 5.82 ms (-45 %) | 10.36 MiB (-31 %) |
| cold-container | cached | 2013 ms (-79 %) | 1911 ms (-80 %) | 57.9 MiB (-58 %) | 99.4 ms (-70 %) | 32.8 MiB (-60 %) | 5.88 ms (-44 %) | 10.31 MiB (-31 %) |
| cold-requests | baseline | 446 ms | 440 ms | 83.7 MiB | 30.0 ms | 15.0 MiB | 9.78 ms | 15.00 MiB |
| cold-requests | optimized | 228 ms (-49 %) | 228 ms (-48 %) | 30.2 MiB (-64 %) | 13.7 ms (-54 %) | 10.4 MiB (-31 %) | 5.21 ms (-47 %) | 10.36 MiB (-31 %) |
| cold-requests | cached | 226 ms (-49 %) | 225 ms (-49 %) | 30.2 MiB (-64 %) | 14.2 ms (-53 %) | 10.4 MiB (-31 %) | 4.74 ms (-52 %) | 10.31 MiB (-31 %) |
