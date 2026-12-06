### CPU per request, p50 (ms)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| no-opcache | noop | 18.96 | 12.96 (-32 %) | 12.99 (-31 %) |
| no-opcache | ping | 27.79 | 22.27 (-20 %) | 21.05 (-24 %) |
| no-opcache | product | 29.22 | 23.62 (-19 %) | 21.73 (-26 %) |
| no-opcache | list | 34.50 | 28.68 (-17 %) | 26.86 (-22 %) |
| no-opcache | mutation | 28.77 | 23.05 (-20 %) | 21.25 (-26 %) |
| opcache | noop | 0.34 | 0.29 (-13 %) | 0.29 (-14 %) |
| opcache | ping | 0.86 | 0.71 (-18 %) | 0.59 (-31 %) |
| opcache | product | 1.57 | 1.42 (-9 %) | 0.97 (-38 %) |
| opcache | list | 6.75 | 6.45 (-4 %) | 5.97 (-12 %) |
| opcache | mutation | 1.00 | 0.92 (-9 %) | 0.67 (-34 %) |
| preload | noop | 0.31 | 0.27 (-11 %) | 0.26 (-14 %) |
| preload | ping | 0.75 | 0.62 (-17 %) | 0.51 (-32 %) |
| preload | product | 1.44 | 1.32 (-8 %) | 0.89 (-39 %) |
| preload | list | 6.57 | 6.32 (-4 %) | 5.89 (-10 %) |
| preload | mutation | 0.93 | 0.84 (-9 %) | 0.59 (-36 %) |
| jit | noop | 0.36 | 0.30 (-16 %) | 0.30 (-18 %) |
| jit | ping | 0.85 | 0.71 (-17 %) | 0.60 (-29 %) |
| jit | product | 1.47 | 1.34 (-8 %) | 0.95 (-35 %) |
| jit | list | 5.45 | 5.16 (-5 %) | 4.77 (-13 %) |
| jit | mutation | 0.98 | 0.90 (-9 %) | 0.67 (-32 %) |
| preload-jit | noop | 0.30 | 0.27 (-12 %) | 0.27 (-11 %) |
| preload-jit | ping | 0.76 | 0.65 (-15 %) | 0.53 (-31 %) |
| preload-jit | product | 1.36 | 1.26 (-7 %) | 0.89 (-35 %) |
| preload-jit | list | 5.19 | 5.03 (-3 %) | 4.73 (-9 %) |
| preload-jit | mutation | 0.91 | 0.84 (-7 %) | 0.61 (-33 %) |

### Peak heap per request (KiB)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| no-opcache | noop | 14518 | 5820 (-60 %) | 5836 (-60 %) |
| no-opcache | ping | 15124 | 9481 (-37 %) | 9059 (-40 %) |
| no-opcache | product | 15454 | 9832 (-36 %) | 9344 (-40 %) |
| no-opcache | list | 15855 | 10234 (-35 %) | 9746 (-39 %) |
| no-opcache | mutation | 14823 | 9383 (-37 %) | 8902 (-40 %) |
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
| no-opcache | noop | 202 | 306 (+51 %) | 306 (+51 %) |
| no-opcache | ping | 140 | 180 (+29 %) | 191 (+37 %) |
| no-opcache | product | 133 | 169 (+27 %) | 183 (+38 %) |
| no-opcache | list | 112 | 138 (+23 %) | 147 (+31 %) |
| no-opcache | mutation | 136 | 173 (+28 %) | 187 (+38 %) |
| opcache | noop | 8649 | 9654 (+12 %) | 9464 (+9 %) |
| opcache | ping | 3962 | 4712 (+19 %) | 5461 (+38 %) |
| opcache | product | 2276 | 2517 (+11 %) | 3495 (+54 %) |
| opcache | list | 570 | 595 (+4 %) | 640 (+12 %) |
| opcache | mutation | 3512 | 3826 (+9 %) | 4917 (+40 %) |
| preload | noop | 9646 | 10440 (+8 %) | 10486 (+9 %) |
| preload | ping | 4384 | 5245 (+20 %) | 6096 (+39 %) |
| preload | product | 2436 | 2650 (+9 %) | 3759 (+54 %) |
| preload | list | 576 | 616 (+7 %) | 657 (+14 %) |
| preload | mutation | 3821 | 4110 (+8 %) | 5522 (+45 %) |
| jit | noop | 8251 | 9271 (+12 %) | 9148 (+11 %) |
| jit | ping | 3994 | 4636 (+16 %) | 5308 (+33 %) |
| jit | product | 2368 | 2630 (+11 %) | 3465 (+46 %) |
| jit | list | 693 | 725 (+5 %) | 792 (+14 %) |
| jit | mutation | 3455 | 3820 (+11 %) | 4869 (+41 %) |
| preload-jit | noop | 9168 | 10644 (+16 %) | 10253 (+12 %) |
| preload-jit | ping | 4244 | 5031 (+19 %) | 5787 (+36 %) |
| preload-jit | product | 2556 | 2756 (+8 %) | 3713 (+45 %) |
| preload-jit | list | 734 | 765 (+4 %) | 805 (+10 %) |
| preload-jit | mutation | 3791 | 4053 (+7 %) | 5224 (+38 %) |
