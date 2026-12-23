# Item 5 alone on master (2026-12-23)

The opt-in cache for parsed and validated documents (commit 5), on top of `master` `62f4f254`, against
that `master`. nginx + PHP-FPM (4 workers), OPcache on, no preload, no JIT, CPU time p50 and peak heap read
inside the process, 3 rounds of 300 sequential requests per query. Load 0.8 to 1.0.

Per schema three runs: `master` against itself (A/A); `master`, `c05` with the cache off and `c05` with
the cache on (`fpm-cached`, APCu pool, `app/config/packages/graphql_document_cache.php`); and `c05` with
the cache off against `master` with the sides swapped. Responses compared byte by byte, each document sent
twice before, so that the cached variant answers from the cache.

Result: with the cache off nothing changes (+-2 %). With the cache on, YAML schema (catalog and 300
filler types): CPU -7 to -28 %; attribute schema with 1000 entities: -4 to -10 %, about the same time per
request saved. A/A at most 1 %, responses byte-identical.
