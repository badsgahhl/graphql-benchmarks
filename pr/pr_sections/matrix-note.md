What the matrix shows:

- **OPcache removes most of the absolute cost for both variants**, and the relative gain stays. On `master`
  a `ping` of the YAML schema drops from 27.8 ms to 0.86 ms with OPcache; the branch is at 22.3 ms and
  0.71 ms. What is left with OPcache is the work per request that this branch reduces.
- **Preloading and the JIT help both variants by about the same amount and do not replace the changes.**
  With OPcache + preload + JIT the branch is still ahead: YAML `ping` -15 %, `product` -7 %, `list` -3 %;
  attribute schema `ping` -36 %, `attr-entity` -33 %, `attr-list` -30 %.
- **The more types a schema has, the larger the gain**: -3 to -18 % CPU with 300 YAML types, -28 to -38 %
  with 3002 types from attributes, over all four OPcache configurations.
- **Peak heap is the same in all four OPcache configurations**: -26 to -39 % (YAML), -31 to -41 %
  (attributes). It is data built per request, not code, so neither preloading nor the JIT touches it.
- **Without OPcache** the branch needs half the time and half the memory with the attribute schema
  (`ping`: 105 ms to 56 ms, 87.5 MiB to 41.5 MiB): less code is loaded per request.
- **The document cache** adds to that for small documents (YAML `product`: -9 % becomes -38 %) and little
  where resolving dominates (`list`: -4 % becomes -12 %).

Throughput (`wrk -t2 -c8`) is measured with the load generator on the same machine, so it is an
indication only: +4 to +20 % with the YAML schema, +39 to +82 % with the attribute schema in the OPcache
configurations. The CPU time per request is the number to compare.
