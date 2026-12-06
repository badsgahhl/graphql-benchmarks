What the matrix shows:

- **OPcache removes most of the absolute cost for both variants**, and the relative gain stays. On `master`
  a `ping` of the YAML schema drops from 36.2 ms to 1.26 ms with OPcache; the branch is at 27.9 ms and
  1.05 ms. What is left with OPcache is the work per request that this branch reduces.
- **Preloading and the JIT help both variants by about the same amount and do not replace the changes.**
  With OPcache + preload + JIT the branch is still ahead: YAML `ping` -17 %, `product` -8 %, `list` -5 %;
  attribute schema `ping` -38 %, `attr-entity` -35 %, `attr-list` -33 %.
- **The more types a schema has, the larger the gain**: -2 to -18 % CPU with 300 YAML types, -32 to -40 %
  with 3002 types from attributes, over all four OPcache configurations.
- **Peak heap is the same in all four OPcache configurations**: -26 to -39 % (YAML), -31 to -41 %
  (attributes). It is data built per request, not code, so neither preloading nor the JIT touches it.
- **Without OPcache** the branch needs half the time and half the memory with the attribute schema
  (166 ms to 84 ms, 87.5 MiB to 41.5 MiB): less code is loaded per request.
- **The document cache** adds to that for small documents (YAML `product`: -9 % becomes -37 %) and little
  where resolving dominates (`list`: -5 % becomes -13 %).

Throughput (`wrk -t2 -c8`) is measured with the load generator on the same four cores, so it is an
indication only: +3 to +22 % with the YAML schema, +27 to +53 % with the attribute schema in the OPcache
configurations. The CPU time per request is the number to compare.
