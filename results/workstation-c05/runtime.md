### attribute-1000

CPU p50 in ms and peak heap in KiB per request; the first column is the reference.

**A/A: master, master** (same responses: yes)

| query | baseline CPU | baseline heap | optimized CPU | optimized heap |
|---|--:|--:|--:|--:|
| noop | 0.31 | 494 | 0.31 (-1 %) | 494 (+0 %) |
| ping | 4.76 | 15009 | 4.77 (+0 %) | 15009 (+0 %) |
| attr-entity | 5.24 | 15204 | 5.26 (+0 %) | 15204 (+0 %) |
| attr-list | 6.39 | 15200 | 6.43 (+1 %) | 15200 (+0 %) |
| attr-mutation | 3.52 | 10336 | 3.54 (+1 %) | 10336 (+0 %) |

**master, c05 cache off, c05 cache on** (same responses: yes)

| query | baseline CPU | baseline heap | optimized CPU | optimized heap | cached CPU | cached heap |
|---|--:|--:|--:|--:|--:|--:|
| noop | 0.31 | 494 | 0.31 (+0 %) | 494 (+0 %) | 0.31 (-1 %) | 494 (+0 %) |
| ping | 4.74 | 15009 | 4.70 (-1 %) | 15010 (+0 %) | 4.55 (-4 %) | 14970 (-0 %) |
| attr-entity | 5.24 | 15204 | 5.19 (-1 %) | 15205 (+0 %) | 4.76 (-9 %) | 15027 (-1 %) |
| attr-list | 6.59 | 15200 | 6.54 (-1 %) | 15200 (+0 %) | 6.19 (-6 %) | 15020 (-1 %) |
| attr-mutation | 3.62 | 10336 | 3.60 (-1 %) | 10336 (+0 %) | 3.26 (-10 %) | 10294 (-0 %) |

**swapped: c05 cache off, master** (same responses: yes)

| query | baseline CPU | baseline heap | optimized CPU | optimized heap |
|---|--:|--:|--:|--:|
| noop | 0.31 | 494 | 0.31 (-2 %) | 494 (+0 %) |
| ping | 4.82 | 15010 | 4.79 (-1 %) | 15009 (-0 %) |
| attr-entity | 5.32 | 15205 | 5.29 (-1 %) | 15204 (-0 %) |
| attr-list | 6.67 | 15200 | 6.56 (-2 %) | 15200 (-0 %) |
| attr-mutation | 3.67 | 10336 | 3.59 (-2 %) | 10336 (-0 %) |

### yaml-300

CPU p50 in ms and peak heap in KiB per request; the first column is the reference.

**A/A: master, master** (same responses: yes)

| query | baseline CPU | baseline heap | optimized CPU | optimized heap |
|---|--:|--:|--:|--:|
| noop | 0.31 | 494 | 0.31 (+0 %) | 494 (+0 %) |
| ping | 0.83 | 1540 | 0.83 (-0 %) | 1540 (+0 %) |
| product | 1.54 | 1704 | 1.53 (-0 %) | 1704 (+0 %) |
| list | 6.94 | 2129 | 6.91 (-0 %) | 2129 (+0 %) |
| mutation | 0.99 | 1120 | 0.99 (-0 %) | 1120 (+0 %) |

**master, c05 cache off, c05 cache on** (same responses: yes)

| query | baseline CPU | baseline heap | optimized CPU | optimized heap | cached CPU | cached heap |
|---|--:|--:|--:|--:|--:|--:|
| noop | 0.31 | 494 | 0.31 (+2 %) | 494 (+0 %) | 0.31 (+1 %) | 494 (+0 %) |
| ping | 0.82 | 1540 | 0.84 (+2 %) | 1540 (+0 %) | 0.71 (-13 %) | 1529 (-1 %) |
| product | 1.55 | 1704 | 1.57 (+1 %) | 1704 (+0 %) | 1.11 (-28 %) | 1754 (+3 %) |
| list | 6.95 | 2129 | 7.00 (+1 %) | 2130 (+0 %) | 6.48 (-7 %) | 2185 (+3 %) |
| mutation | 0.98 | 1120 | 1.00 (+2 %) | 1120 (+0 %) | 0.73 (-25 %) | 1066 (-5 %) |

**swapped: c05 cache off, master** (same responses: yes)

| query | baseline CPU | baseline heap | optimized CPU | optimized heap |
|---|--:|--:|--:|--:|
| noop | 0.32 | 494 | 0.32 (+0 %) | 494 (+0 %) |
| ping | 0.82 | 1540 | 0.83 (+0 %) | 1540 (-0 %) |
| product | 1.53 | 1704 | 1.54 (+1 %) | 1704 (-0 %) |
| list | 7.00 | 2130 | 6.99 (-0 %) | 2129 (-0 %) |
| mutation | 0.98 | 1120 | 0.98 (-1 %) | 1120 (-0 %) |

