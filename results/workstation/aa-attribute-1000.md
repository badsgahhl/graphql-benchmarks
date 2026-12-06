### CPU per request, p50 (ms)

| configuration | scenario | baseline | optimized |
|---|---|--:|--:|
| opcache | noop | 0.35 | 0.35 (-0 %) |
| opcache | ping | 4.46 | 4.43 (-1 %) |
| opcache | attr-entity | 4.89 | 4.88 (-0 %) |
| opcache | attr-list | 6.17 | 6.12 (-1 %) |
| opcache | attr-mutation | 3.30 | 3.28 (-1 %) |

### Peak heap per request (KiB)

| configuration | scenario | baseline | optimized |
|---|---|--:|--:|
| opcache | noop | 565 | 565 (+0 %) |
| opcache | ping | 15292 | 15292 (+0 %) |
| opcache | attr-entity | 15359 | 15359 (+0 %) |
| opcache | attr-list | 15355 | 15355 (+0 %) |
| opcache | attr-mutation | 10489 | 10489 (+0 %) |

### Throughput (req/s, wrk)

| configuration | scenario | baseline | optimized |
|---|---|--:|--:|
| opcache | noop | 8267 | 8385 (+1 %) |
| opcache | ping | 505 | 507 (+0 %) |
| opcache | attr-entity | 474 | 466 (-2 %) |
| opcache | attr-list | 416 | 418 (+0 %) |
| opcache | attr-mutation | 753 | 761 (+1 %) |
