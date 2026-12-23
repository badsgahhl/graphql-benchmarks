# Item 3 alone on master (2026-12-23)

Building field definitions only for the fields a query uses (commit 3), on top of `master` `62f4f254`,
against that `master`. Same setup as `results/workstation-c02`: nginx + PHP-FPM (4 workers), OPcache on,
no preload, no JIT, CPU time p50 and peak heap read inside the process, 3 rounds of 300 sequential
requests per query. Per schema: `master` against itself (A/A), `master` -> `c03`, and `c03` -> `master`
with the sides swapped. Load 0.9 to 1.4.

Three schemas, as the effect depends on how wide the touched types are: attributes with 1000 entities
(2001 root query fields), attributes with 300 entities (601), YAML catalog with 300 filler types (85).

Result: CPU -13 to -18 % and peak heap -10 to -11 % with 2001 root fields, CPU -7 to -14 % and peak heap
-8 to -9 % with 601, no change with 85. A/A at most 1 %, the swapped run shows the same, responses
byte-identical.
