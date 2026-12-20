### CPU per request, p50 (ms)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| opcache | noop | 0.34 | 0.30 (-12 %) | 0.30 (-13 %) |
| opcache | ping | 0.90 | 0.75 (-16 %) | 0.62 (-31 %) |
| opcache | product | 1.69 | 1.55 (-8 %) | 1.05 (-38 %) |
| opcache | list | 7.13 | 6.88 (-4 %) | 6.29 (-12 %) |
| opcache | mutation | 1.06 | 0.98 (-8 %) | 0.70 (-34 %) |
| preload-jit | noop | 0.36 | 0.33 (-9 %) | 0.33 (-8 %) |
| preload-jit | ping | 0.78 | 0.66 (-15 %) | 0.54 (-30 %) |
| preload-jit | product | 1.48 | 1.40 (-5 %) | 0.97 (-35 %) |
| preload-jit | list | 5.40 | 5.30 (-2 %) | 4.86 (-10 %) |
| preload-jit | mutation | 0.96 | 0.88 (-8 %) | 0.64 (-33 %) |

### Peak heap per request (KiB)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| opcache | noop | 565 | 494 (-13 %) | 494 (-13 %) |
| opcache | ping | 1610 | 1029 (-36 %) | 962 (-40 %) |
| opcache | product | 1774 | 1256 (-29 %) | 1195 (-33 %) |
| opcache | list | 2200 | 1634 (-26 %) | 1626 (-26 %) |
| opcache | mutation | 1190 | 745 (-37 %) | 709 (-40 %) |
| preload-jit | noop | 560 | 485 (-13 %) | 485 (-13 %) |
| preload-jit | ping | 1599 | 1012 (-37 %) | 945 (-41 %) |
| preload-jit | product | 1759 | 1225 (-30 %) | 1174 (-33 %) |
| preload-jit | list | 2184 | 1613 (-26 %) | 1604 (-27 %) |
| preload-jit | mutation | 1174 | 725 (-38 %) | 689 (-41 %) |

### Throughput (req/s, wrk)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| opcache | noop | 8408 | 9287 (+10 %) | 9163 (+9 %) |
| opcache | ping | 3827 | 4474 (+17 %) | 5350 (+40 %) |
| opcache | product | 2191 | 2399 (+9 %) | 3317 (+51 %) |
| opcache | list | 546 | 575 (+5 %) | 624 (+14 %) |
| opcache | mutation | 3413 | 3712 (+9 %) | 4841 (+42 %) |
| preload-jit | noop | 8835 | 10020 (+13 %) | 9662 (+9 %) |
| preload-jit | ping | 4198 | 4931 (+17 %) | 5417 (+29 %) |
| preload-jit | product | 2065 | 2491 (+21 %) | 3433 (+66 %) |
| preload-jit | list | 662 | 724 (+9 %) | 768 (+16 %) |
| preload-jit | mutation | 3454 | 3811 (+10 %) | 4899 (+42 %) |
