## Does it still matter with OPcache, preloading and the JIT?

Same benchmark, FPM restarted with five runtime configurations; `master`, this branch and this branch
with the document cache on APCu are compared inside each configuration (`scripts/matrix.py`).

<details>
<summary><b>YAML schema (300 filler types)</b>: CPU per request (p50) in every configuration</summary>

| configuration | scenario | `master` | this branch | + document cache |
|---|---|--:|--:|--:|
| no OPcache | `ping` | 36.23 ms | 27.92 ms (-23 %) | 26.33 ms (-27 %) |
| no OPcache | `product` | 38.26 ms | 30.35 ms (-21 %) | 27.77 ms (-27 %) |
| no OPcache | `list` | 45.60 ms | 37.18 ms (-18 %) | 34.74 ms (-24 %) |
| OPcache | `ping` | 1.26 ms | 1.05 ms (-17 %) | 0.89 ms (-29 %) |
| OPcache | `product` | 2.15 ms | 1.95 ms (-9 %) | 1.36 ms (-37 %) |
| OPcache | `list` | 9.12 ms | 8.67 ms (-5 %) | 7.92 ms (-13 %) |
| OPcache + preload | `ping` | 1.15 ms | 0.94 ms (-18 %) | 0.80 ms (-30 %) |
| OPcache + preload | `product` | 2.08 ms | 1.88 ms (-10 %) | 1.30 ms (-37 %) |
| OPcache + preload | `list` | 8.45 ms | 8.30 ms (-2 %) | 7.48 ms (-11 %) |
| OPcache + JIT | `ping` | 1.38 ms | 1.24 ms (-10 %) | 1.01 ms (-27 %) |
| OPcache + JIT | `product` | 2.12 ms | 1.96 ms (-7 %) | 1.40 ms (-34 %) |
| OPcache + JIT | `list` | 7.46 ms | 7.19 ms (-4 %) | 6.57 ms (-12 %) |
| OPcache + preload + JIT | `ping` | 1.40 ms | 1.16 ms (-17 %) | 0.98 ms (-30 %) |
| OPcache + preload + JIT | `product` | 1.98 ms | 1.83 ms (-8 %) | 1.30 ms (-34 %) |
| OPcache + preload + JIT | `list` | 6.96 ms | 6.62 ms (-5 %) | 6.24 ms (-10 %) |

All scenarios, peak heap and throughput: [`results/matrix-yaml-300.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/matrix-yaml-300.md)

</details>

<details>
<summary><b>Attribute schema (1000 entities, 3002 types)</b>: CPU per request (p50) in every configuration</summary>

| configuration | scenario | `master` | this branch | + document cache |
|---|---|--:|--:|--:|
| no OPcache | `ping` | 166.14 ms | 84.03 ms (-49 %) | 81.85 ms (-51 %) |
| no OPcache | `attr-entity` | 164.66 ms | 84.54 ms (-49 %) | 83.04 ms (-50 %) |
| no OPcache | `attr-list` | 161.66 ms | 82.89 ms (-49 %) | 81.08 ms (-50 %) |
| OPcache | `ping` | 7.03 ms | 4.21 ms (-40 %) | 3.66 ms (-48 %) |
| OPcache | `attr-entity` | 7.55 ms | 4.70 ms (-38 %) | 3.83 ms (-49 %) |
| OPcache | `attr-list` | 9.19 ms | 6.17 ms (-33 %) | 5.34 ms (-42 %) |
| OPcache + preload | `ping` | 6.21 ms | 3.79 ms (-39 %) | 3.30 ms (-47 %) |
| OPcache + preload | `attr-entity` | 7.12 ms | 4.67 ms (-34 %) | 3.69 ms (-48 %) |
| OPcache + preload | `attr-list` | 9.54 ms | 6.45 ms (-32 %) | 5.63 ms (-41 %) |
| OPcache + JIT | `ping` | 6.25 ms | 3.79 ms (-39 %) | 3.37 ms (-46 %) |
| OPcache + JIT | `attr-entity` | 7.72 ms | 4.81 ms (-38 %) | 3.96 ms (-49 %) |
| OPcache + JIT | `attr-list` | 9.46 ms | 6.20 ms (-34 %) | 5.32 ms (-44 %) |
| OPcache + preload + JIT | `ping` | 6.06 ms | 3.77 ms (-38 %) | 3.23 ms (-47 %) |
| OPcache + preload + JIT | `attr-entity` | 8.02 ms | 5.18 ms (-35 %) | 4.13 ms (-48 %) |
| OPcache + preload + JIT | `attr-list` | 9.50 ms | 6.41 ms (-33 %) | 5.47 ms (-42 %) |

All scenarios, peak heap and throughput: [`results/matrix-attribute-1000.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/matrix-attribute-1000.md)

</details>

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
