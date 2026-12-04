### CPU per request, p50 (ms)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| no-opcache | noop | 100.44 | 25.67 (-74 %) | 25.71 (-74 %) |
| no-opcache | ping | 166.14 | 84.03 (-49 %) | 81.85 (-51 %) |
| no-opcache | attr-entity | 164.66 | 84.54 (-49 %) | 83.04 (-50 %) |
| no-opcache | attr-list | 161.66 | 82.89 (-49 %) | 81.08 (-50 %) |
| no-opcache | attr-mutation | 163.20 | 83.07 (-49 %) | 80.41 (-51 %) |
| opcache | noop | 0.58 | 0.49 (-16 %) | 0.49 (-15 %) |
| opcache | ping | 7.03 | 4.21 (-40 %) | 3.66 (-48 %) |
| opcache | attr-entity | 7.55 | 4.70 (-38 %) | 3.83 (-49 %) |
| opcache | attr-list | 9.19 | 6.17 (-33 %) | 5.34 (-42 %) |
| opcache | attr-mutation | 5.16 | 3.20 (-38 %) | 2.63 (-49 %) |
| preload | noop | 0.47 | 0.39 (-16 %) | 0.39 (-16 %) |
| preload | ping | 6.21 | 3.79 (-39 %) | 3.30 (-47 %) |
| preload | attr-entity | 7.12 | 4.67 (-34 %) | 3.69 (-48 %) |
| preload | attr-list | 9.54 | 6.45 (-32 %) | 5.63 (-41 %) |
| preload | attr-mutation | 4.23 | 2.77 (-35 %) | 2.10 (-50 %) |
| jit | noop | 0.64 | 0.51 (-21 %) | 0.52 (-19 %) |
| jit | ping | 6.25 | 3.79 (-39 %) | 3.37 (-46 %) |
| jit | attr-entity | 7.72 | 4.81 (-38 %) | 3.96 (-49 %) |
| jit | attr-list | 9.46 | 6.20 (-34 %) | 5.32 (-44 %) |
| jit | attr-mutation | 4.42 | 2.95 (-33 %) | 2.29 (-48 %) |
| preload-jit | noop | 0.47 | 0.39 (-17 %) | 0.40 (-16 %) |
| preload-jit | ping | 6.06 | 3.77 (-38 %) | 3.23 (-47 %) |
| preload-jit | attr-entity | 8.02 | 5.18 (-35 %) | 4.13 (-48 %) |
| preload-jit | attr-list | 9.50 | 6.41 (-33 %) | 5.47 (-42 %) |
| preload-jit | attr-mutation | 4.99 | 3.12 (-37 %) | 2.57 (-49 %) |

### Peak heap per request (KiB)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| no-opcache | noop | 89609 | 13696 (-85 %) | 13719 (-85 %) |
| no-opcache | ping | 89610 | 42524 (-53 %) | 42103 (-53 %) |
| no-opcache | attr-entity | 89611 | 42881 (-52 %) | 42382 (-53 %) |
| no-opcache | attr-list | 89611 | 42894 (-52 %) | 42405 (-53 %) |
| no-opcache | attr-mutation | 89611 | 38664 (-57 %) | 38181 (-57 %) |
| opcache | noop | 565 | 494 (-13 %) | 494 (-13 %) |
| opcache | ping | 15292 | 10458 (-32 %) | 10418 (-32 %) |
| opcache | attr-entity | 15359 | 10612 (-31 %) | 10557 (-31 %) |
| opcache | attr-list | 15355 | 10591 (-31 %) | 10611 (-31 %) |
| opcache | attr-mutation | 10489 | 6293 (-40 %) | 6256 (-40 %) |
| preload | noop | 559 | 485 (-13 %) | 485 (-13 %) |
| preload | ping | 15273 | 10440 (-32 %) | 10400 (-32 %) |
| preload | attr-entity | 15339 | 10524 (-31 %) | 10473 (-32 %) |
| preload | attr-list | 15334 | 10567 (-31 %) | 10523 (-31 %) |
| preload | attr-mutation | 10468 | 6217 (-41 %) | 6232 (-40 %) |
| jit | noop | 566 | 494 (-13 %) | 494 (-13 %) |
| jit | ping | 15387 | 10529 (-32 %) | 10492 (-32 %) |
| jit | attr-entity | 15454 | 10684 (-31 %) | 10628 (-31 %) |
| jit | attr-list | 15450 | 10662 (-31 %) | 10682 (-31 %) |
| jit | attr-mutation | 10553 | 6333 (-40 %) | 6295 (-40 %) |
| preload-jit | noop | 560 | 485 (-13 %) | 485 (-13 %) |
| preload-jit | ping | 15368 | 10511 (-32 %) | 10470 (-32 %) |
| preload-jit | attr-entity | 15434 | 10649 (-31 %) | 10604 (-31 %) |
| preload-jit | attr-list | 15429 | 10638 (-31 %) | 10658 (-31 %) |
| preload-jit | attr-mutation | 10531 | 6257 (-41 %) | 6272 (-40 %) |

### Throughput (req/s, wrk)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| no-opcache | noop | 37 | 151 (+304 %) | 155 (+314 %) |
| no-opcache | ping | 23 | 44 (+92 %) | 46 (+102 %) |
| no-opcache | attr-entity | 24 | 45 (+90 %) | 47 (+100 %) |
| no-opcache | attr-list | 22 | 44 (+103 %) | 46 (+110 %) |
| no-opcache | attr-mutation | 22 | 44 (+96 %) | 47 (+107 %) |
| opcache | noop | 4157 | 4504 (+8 %) | 4497 (+8 %) |
| opcache | ping | 565 | 834 (+48 %) | 930 (+65 %) |
| opcache | attr-entity | 565 | 866 (+53 %) | 941 (+67 %) |
| opcache | attr-list | 428 | 601 (+41 %) | 642 (+50 %) |
| opcache | attr-mutation | 689 | 1010 (+47 %) | 1225 (+78 %) |
| preload | noop | 5093 | 5652 (+11 %) | 5813 (+14 %) |
| preload | ping | 650 | 906 (+39 %) | 984 (+51 %) |
| preload | attr-entity | 618 | 851 (+38 %) | 916 (+48 %) |
| preload | attr-list | 495 | 628 (+27 %) | 629 (+27 %) |
| preload | attr-mutation | 893 | 1246 (+40 %) | 1420 (+59 %) |
| jit | noop | 4157 | 4885 (+17 %) | 5086 (+22 %) |
| jit | ping | 548 | 779 (+42 %) | 890 (+62 %) |
| jit | attr-entity | 614 | 812 (+32 %) | 799 (+30 %) |
| jit | attr-list | 448 | 679 (+52 %) | 737 (+65 %) |
| jit | attr-mutation | 868 | 1193 (+37 %) | 1364 (+57 %) |
| preload-jit | noop | 4691 | 5039 (+7 %) | 5458 (+16 %) |
| preload-jit | ping | 605 | 919 (+52 %) | 1013 (+67 %) |
| preload-jit | attr-entity | 540 | 730 (+35 %) | 764 (+42 %) |
| preload-jit | attr-list | 439 | 616 (+40 %) | 631 (+44 %) |
| preload-jit | attr-mutation | 766 | 1121 (+46 %) | 1253 (+64 %) |
