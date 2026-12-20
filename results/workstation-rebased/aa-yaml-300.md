### CPU per request, p50 (ms)

| configuration | scenario | baseline | optimized |
|---|---|--:|--:|
| opcache | noop | 0.38 | 0.38 (+0 %) |
| opcache | ping | 0.86 | 0.87 (+1 %) |
| opcache | product | 1.61 | 1.60 (-1 %) |
| opcache | list | 7.05 | 7.07 (+0 %) |
| opcache | mutation | 1.04 | 1.04 (-1 %) |

### Peak heap per request (KiB)

| configuration | scenario | baseline | optimized |
|---|---|--:|--:|
| opcache | noop | 565 | 565 (+0 %) |
| opcache | ping | 1610 | 1610 (+0 %) |
| opcache | product | 1774 | 1774 (+0 %) |
| opcache | list | 2200 | 2200 (+0 %) |
| opcache | mutation | 1190 | 1190 (+0 %) |

### Throughput (req/s, wrk)

| configuration | scenario | baseline | optimized |
|---|---|--:|--:|
| opcache | noop | 8064 | 8060 (-0 %) |
| opcache | ping | 3790 | 3835 (+1 %) |
| opcache | product | 2148 | 2134 (-1 %) |
| opcache | list | 524 | 520 (-1 %) |
| opcache | mutation | 3228 | 3177 (-2 %) |
