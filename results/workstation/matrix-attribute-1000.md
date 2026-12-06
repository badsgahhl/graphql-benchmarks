### CPU per request, p50 (ms)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| no-opcache | noop | 63.91 | 18.82 (-71 %) | 18.68 (-71 %) |
| no-opcache | ping | 105.20 | 55.50 (-47 %) | 54.09 (-49 %) |
| no-opcache | attr-entity | 105.38 | 56.57 (-46 %) | 54.76 (-48 %) |
| no-opcache | attr-list | 105.93 | 57.21 (-46 %) | 55.04 (-48 %) |
| no-opcache | attr-mutation | 104.97 | 56.19 (-46 %) | 54.48 (-48 %) |
| opcache | noop | 0.36 | 0.30 (-18 %) | 0.29 (-19 %) |
| opcache | ping | 4.48 | 2.80 (-38 %) | 2.64 (-41 %) |
| opcache | attr-entity | 4.96 | 3.29 (-34 %) | 2.90 (-42 %) |
| opcache | attr-list | 6.07 | 4.29 (-29 %) | 3.94 (-35 %) |
| opcache | attr-mutation | 3.31 | 2.11 (-36 %) | 1.81 (-46 %) |
| preload | noop | 0.29 | 0.25 (-13 %) | 0.24 (-15 %) |
| preload | ping | 4.33 | 2.80 (-35 %) | 2.58 (-41 %) |
| preload | attr-entity | 4.78 | 3.25 (-32 %) | 2.82 (-41 %) |
| preload | attr-list | 6.13 | 4.40 (-28 %) | 4.00 (-35 %) |
| preload | attr-mutation | 3.21 | 2.04 (-37 %) | 1.72 (-47 %) |
| jit | noop | 0.35 | 0.29 (-16 %) | 0.29 (-16 %) |
| jit | ping | 4.32 | 2.77 (-36 %) | 2.57 (-40 %) |
| jit | attr-entity | 4.77 | 3.21 (-33 %) | 2.82 (-41 %) |
| jit | attr-list | 5.81 | 4.06 (-30 %) | 3.71 (-36 %) |
| jit | attr-mutation | 3.31 | 2.12 (-36 %) | 1.80 (-46 %) |
| preload-jit | noop | 0.33 | 0.27 (-18 %) | 0.27 (-18 %) |
| preload-jit | ping | 4.37 | 2.80 (-36 %) | 2.63 (-40 %) |
| preload-jit | attr-entity | 4.78 | 3.19 (-33 %) | 2.85 (-40 %) |
| preload-jit | attr-list | 5.73 | 4.02 (-30 %) | 3.73 (-35 %) |
| preload-jit | attr-mutation | 3.23 | 2.07 (-36 %) | 1.76 (-46 %) |

### Peak heap per request (KiB)

| configuration | scenario | baseline | optimized | cached |
|---|---|--:|--:|--:|
| no-opcache | noop | 89609 | 13696 (-85 %) | 13719 (-85 %) |
| no-opcache | ping | 89610 | 42524 (-53 %) | 42103 (-53 %) |
| no-opcache | attr-entity | 89610 | 42881 (-52 %) | 42383 (-53 %) |
| no-opcache | attr-list | 89610 | 42894 (-52 %) | 42405 (-53 %) |
| no-opcache | attr-mutation | 89610 | 38664 (-57 %) | 38181 (-57 %) |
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
| no-opcache | noop | 56 | 201 (+260 %) | 204 (+264 %) |
| no-opcache | ping | 34 | 64 (+90 %) | 65 (+93 %) |
| no-opcache | attr-entity | 33 | 61 (+87 %) | 65 (+96 %) |
| no-opcache | attr-list | 33 | 60 (+83 %) | 64 (+94 %) |
| no-opcache | attr-mutation | 34 | 64 (+92 %) | 66 (+96 %) |
| opcache | noop | 8548 | 9234 (+8 %) | 9372 (+10 %) |
| opcache | ping | 507 | 772 (+52 %) | 802 (+58 %) |
| opcache | attr-entity | 479 | 711 (+48 %) | 769 (+61 %) |
| opcache | attr-list | 416 | 592 (+42 %) | 627 (+51 %) |
| opcache | attr-mutation | 781 | 1342 (+72 %) | 1555 (+99 %) |
| preload | noop | 9118 | 10412 (+14 %) | 10152 (+11 %) |
| preload | ping | 517 | 782 (+51 %) | 816 (+58 %) |
| preload | attr-entity | 465 | 711 (+53 %) | 762 (+64 %) |
| preload | attr-list | 418 | 581 (+39 %) | 623 (+49 %) |
| preload | attr-mutation | 780 | 1417 (+82 %) | 1592 (+104 %) |
| jit | noop | 8186 | 9082 (+11 %) | 9112 (+11 %) |
| jit | ping | 510 | 759 (+49 %) | 803 (+57 %) |
| jit | attr-entity | 472 | 686 (+45 %) | 757 (+60 %) |
| jit | attr-list | 424 | 593 (+40 %) | 646 (+52 %) |
| jit | attr-mutation | 733 | 1308 (+78 %) | 1488 (+103 %) |
| preload-jit | noop | 8489 | 9885 (+16 %) | 10450 (+23 %) |
| preload-jit | ping | 475 | 712 (+50 %) | 760 (+60 %) |
| preload-jit | attr-entity | 456 | 661 (+45 %) | 709 (+55 %) |
| preload-jit | attr-list | 426 | 610 (+43 %) | 606 (+42 %) |
| preload-jit | attr-mutation | 769 | 1357 (+76 %) | 1536 (+100 %) |
