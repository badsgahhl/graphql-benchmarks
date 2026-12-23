# Item 4 alone on master (2026-12-23)

Trimming the per-field overhead of resolver wrappers and the default resolver (commit 4), on top of
`master` `62f4f254`, against that `master`. Same setup as `results/workstation-c02`: nginx + PHP-FPM
(4 workers), OPcache on, no preload, no JIT, CPU time p50 and peak heap read inside the process, 3 rounds
of 300 sequential requests per query. Per schema: `master` against itself (A/A), `master` -> `c04`, and
`c04` -> `master` with the sides swapped. Load 1.0 to 1.4.

Result: no clear gain. Attribute schema with 1000 entities: the list of 50 entities is 3 to 6 % faster,
everything else within the A/A difference of up to 2 %. YAML schema with 300 filler types, including
the list of 50 products: -3 to +2 %. Peak heap unchanged. Responses byte-identical. The earlier per-commit
ladder (`results/ladder-runtime-*-c03-c04.json`) showed the same picture: -7 % on the attribute list,
-2 % or less elsewhere.
