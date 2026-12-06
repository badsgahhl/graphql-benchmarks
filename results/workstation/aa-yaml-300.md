### CPU per request, p50 (ms)

| configuration | scenario | baseline | optimized |
|---|---|--:|--:|
| opcache | noop | 0.34 | 0.34 (-0 %) |
| opcache | ping | 0.83 | 0.82 (-1 %) |
| opcache | product | 1.58 | 1.56 (-1 %) |
| opcache | list | 6.94 | 6.96 (+0 %) |
| opcache | mutation | 1.00 | 1.00 (+0 %) |

### Peak heap per request (KiB)

| configuration | scenario | baseline | optimized |
|---|---|--:|--:|
| opcache | noop | 565 | 565 (+0 %) |
| opcache | ping | 1628 | 1628 (+0 %) |
| opcache | product | 1783 | 1783 (+0 %) |
| opcache | list | 2207 | 2207 (+0 %) |
| opcache | mutation | 1194 | 1194 (+0 %) |

### Throughput (req/s, wrk)

| configuration | scenario | baseline | optimized |
|---|---|--:|--:|
| opcache | noop | 8689 | 8621 (-1 %) |
| opcache | ping | 3984 | 4013 (+1 %) |
| opcache | product | 2301 | 2289 (-1 %) |
| opcache | list | 565 | 565 (+0 %) |
| opcache | mutation | 3504 | 3494 (-0 %) |
