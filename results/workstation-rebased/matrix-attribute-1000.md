### CPU per request, p50 (ms)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| opcache | noop | 0.40 | 0.38 (-7 %) | 0.35 (-14 %) |
| opcache | ping | 5.08 | 3.35 (-34 %) | 3.19 (-37 %) |
| opcache | attr-entity | 5.34 | 3.69 (-31 %) | 3.30 (-38 %) |
| opcache | attr-list | 8.10 | 5.87 (-28 %) | 5.48 (-32 %) |
| opcache | attr-mutation | 3.63 | 2.42 (-33 %) | 2.11 (-42 %) |
| preload-jit | noop | 0.33 | 0.30 (-12 %) | 0.29 (-13 %) |
| preload-jit | ping | 4.50 | 3.00 (-33 %) | 2.82 (-37 %) |
| preload-jit | attr-entity | 5.72 | 3.92 (-31 %) | 3.53 (-38 %) |
| preload-jit | attr-list | 6.73 | 4.85 (-28 %) | 4.43 (-34 %) |
| preload-jit | attr-mutation | 3.70 | 2.53 (-32 %) | 2.19 (-41 %) |

### Peak heap per request (KiB)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| opcache | noop | 565 | 494 (-13 %) | 494 (-13 %) |
| opcache | ping | 15208 | 10459 (-31 %) | 10419 (-31 %) |
| opcache | attr-entity | 15274 | 10615 (-31 %) | 10561 (-31 %) |
| opcache | attr-list | 15270 | 10594 (-31 %) | 10614 (-30 %) |
| opcache | attr-mutation | 10406 | 6295 (-40 %) | 6258 (-40 %) |
| preload-jit | noop | 560 | 485 (-13 %) | 485 (-13 %) |
| preload-jit | ping | 15307 | 10512 (-31 %) | 10471 (-32 %) |
| preload-jit | attr-entity | 15373 | 10663 (-31 %) | 10607 (-31 %) |
| preload-jit | attr-list | 15368 | 10641 (-31 %) | 10661 (-31 %) |
| preload-jit | attr-mutation | 10472 | 6259 (-40 %) | 6274 (-40 %) |

### Throughput (req/s, wrk)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| opcache | noop | 4130 | 5771 (+40 %) | 8477 (+105 %) |
| opcache | ping | 270 | 384 (+42 %) | 413 (+53 %) |
| opcache | attr-entity | 355 | 527 (+49 %) | 394 (+11 %) |
| opcache | attr-list | 249 | 301 (+21 %) | 291 (+17 %) |
| opcache | attr-mutation | 476 | 624 (+31 %) | 757 (+59 %) |
| preload-jit | noop | 8650 | 9464 (+9 %) | 8158 (-6 %) |
| preload-jit | ping | 401 | 514 (+28 %) | 572 (+43 %) |
| preload-jit | attr-entity | 307 | 488 (+59 %) | 440 (+43 %) |
| preload-jit | attr-list | 295 | 405 (+37 %) | 442 (+50 %) |
| preload-jit | attr-mutation | 577 | 907 (+57 %) | 827 (+43 %) |
