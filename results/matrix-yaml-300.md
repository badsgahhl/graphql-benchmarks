### CPU per request, p50 (ms)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| no-opcache | noop | 26.24 | 17.56 (-33 %) | 17.29 (-34 %) |
| no-opcache | ping | 36.23 | 27.92 (-23 %) | 26.33 (-27 %) |
| no-opcache | product | 38.26 | 30.35 (-21 %) | 27.77 (-27 %) |
| no-opcache | list | 45.60 | 37.18 (-18 %) | 34.74 (-24 %) |
| no-opcache | mutation | 38.02 | 29.75 (-22 %) | 27.43 (-28 %) |
| opcache | noop | 0.54 | 0.43 (-20 %) | 0.47 (-12 %) |
| opcache | ping | 1.26 | 1.05 (-17 %) | 0.89 (-29 %) |
| opcache | product | 2.15 | 1.95 (-9 %) | 1.36 (-37 %) |
| opcache | list | 9.12 | 8.67 (-5 %) | 7.92 (-13 %) |
| opcache | mutation | 1.41 | 1.29 (-8 %) | 0.95 (-33 %) |
| preload | noop | 0.53 | 0.47 (-12 %) | 0.46 (-14 %) |
| preload | ping | 1.15 | 0.94 (-18 %) | 0.80 (-30 %) |
| preload | product | 2.08 | 1.88 (-10 %) | 1.30 (-37 %) |
| preload | list | 8.45 | 8.30 (-2 %) | 7.48 (-11 %) |
| preload | mutation | 1.41 | 1.28 (-9 %) | 0.95 (-33 %) |
| jit | noop | 0.53 | 0.45 (-15 %) | 0.45 (-15 %) |
| jit | ping | 1.38 | 1.24 (-10 %) | 1.01 (-27 %) |
| jit | product | 2.12 | 1.96 (-7 %) | 1.40 (-34 %) |
| jit | list | 7.46 | 7.19 (-4 %) | 6.57 (-12 %) |
| jit | mutation | 1.48 | 1.37 (-8 %) | 1.02 (-31 %) |
| preload-jit | noop | 0.57 | 0.49 (-14 %) | 0.51 (-11 %) |
| preload-jit | ping | 1.40 | 1.16 (-17 %) | 0.98 (-30 %) |
| preload-jit | product | 1.98 | 1.83 (-8 %) | 1.30 (-34 %) |
| preload-jit | list | 6.96 | 6.62 (-5 %) | 6.24 (-10 %) |
| preload-jit | mutation | 1.42 | 1.25 (-12 %) | 0.93 (-35 %) |

### Peak heap per request (KiB)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| no-opcache | noop | 14518 | 5820 (-60 %) | 5836 (-60 %) |
| no-opcache | ping | 15125 | 9481 (-37 %) | 9059 (-40 %) |
| no-opcache | product | 15454 | 9832 (-36 %) | 9344 (-40 %) |
| no-opcache | list | 15855 | 10234 (-35 %) | 9745 (-39 %) |
| no-opcache | mutation | 14823 | 9383 (-37 %) | 8901 (-40 %) |
| opcache | noop | 565 | 494 (-13 %) | 494 (-13 %) |
| opcache | ping | 1628 | 1028 (-37 %) | 961 (-41 %) |
| opcache | product | 1783 | 1252 (-30 %) | 1191 (-33 %) |
| opcache | list | 2207 | 1630 (-26 %) | 1622 (-27 %) |
| opcache | mutation | 1194 | 743 (-38 %) | 707 (-41 %) |
| preload | noop | 559 | 485 (-13 %) | 485 (-13 %) |
| preload | ping | 1608 | 1009 (-37 %) | 941 (-41 %) |
| preload | product | 1758 | 1181 (-33 %) | 1167 (-34 %) |
| preload | list | 2183 | 1607 (-26 %) | 1598 (-27 %) |
| preload | mutation | 1172 | 721 (-38 %) | 665 (-43 %) |
| jit | noop | 566 | 494 (-13 %) | 494 (-13 %) |
| jit | ping | 1635 | 1031 (-37 %) | 1020 (-38 %) |
| jit | product | 1790 | 1256 (-30 %) | 1258 (-30 %) |
| jit | list | 2214 | 1632 (-26 %) | 1688 (-24 %) |
| jit | mutation | 1198 | 808 (-33 %) | 751 (-37 %) |
| preload-jit | noop | 560 | 485 (-13 %) | 485 (-13 %) |
| preload-jit | ping | 1615 | 1011 (-37 %) | 944 (-42 %) |
| preload-jit | product | 1765 | 1184 (-33 %) | 1170 (-34 %) |
| preload-jit | list | 2189 | 1609 (-27 %) | 1600 (-27 %) |
| preload-jit | mutation | 1176 | 722 (-39 %) | 686 (-42 %) |

### Throughput (req/s, wrk)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| no-opcache | noop | 154 | 225 (+46 %) | 229 (+49 %) |
| no-opcache | ping | 110 | 138 (+26 %) | 148 (+34 %) |
| no-opcache | product | 103 | 131 (+28 %) | 145 (+41 %) |
| no-opcache | list | 88 | 105 (+19 %) | 115 (+30 %) |
| no-opcache | mutation | 102 | 131 (+27 %) | 141 (+38 %) |
| opcache | noop | 4536 | 5542 (+22 %) | 5305 (+17 %) |
| opcache | ping | 2394 | 2710 (+13 %) | 3123 (+30 %) |
| opcache | product | 1458 | 1605 (+10 %) | 2175 (+49 %) |
| opcache | list | 410 | 427 (+4 %) | 473 (+15 %) |
| opcache | mutation | 2200 | 2389 (+9 %) | 2825 (+28 %) |
| preload | noop | 5219 | 6145 (+18 %) | 5741 (+10 %) |
| preload | ping | 2366 | 2761 (+17 %) | 3296 (+39 %) |
| preload | product | 1517 | 1674 (+10 %) | 2176 (+43 %) |
| preload | list | 430 | 442 (+3 %) | 474 (+10 %) |
| preload | mutation | 2053 | 2225 (+8 %) | 3146 (+53 %) |
| jit | noop | 4672 | 4991 (+7 %) | 5127 (+10 %) |
| jit | ping | 2040 | 2201 (+8 %) | 2610 (+28 %) |
| jit | product | 1428 | 1503 (+5 %) | 2092 (+46 %) |
| jit | list | 516 | 533 (+3 %) | 569 (+10 %) |
| jit | mutation | 2072 | 2274 (+10 %) | 2842 (+37 %) |
| preload-jit | noop | 4578 | 4927 (+8 %) | 4705 (+3 %) |
| preload-jit | ping | 1957 | 2386 (+22 %) | 2828 (+45 %) |
| preload-jit | product | 1629 | 1768 (+9 %) | 2312 (+42 %) |
| preload-jit | list | 528 | 545 (+3 %) | 572 (+8 %) |
| preload-jit | mutation | 2127 | 2470 (+16 %) | 2896 (+36 %) |
