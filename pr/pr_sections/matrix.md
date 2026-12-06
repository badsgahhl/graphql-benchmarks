## Does it still matter with OPcache, preloading and the JIT?

Same benchmark, FPM restarted with five runtime configurations; `master`, this branch and this branch
with the document cache on APCu are compared inside each configuration (`scripts/matrix.py`).

<details>
<summary><b>YAML schema (300 filler types)</b>: CPU per request (p50) in every configuration</summary>

| configuration | scenario | `master` | this branch | + document cache |
|---|---|--:|--:|--:|
| no OPcache | `ping` | 27.79 ms | 22.27 ms (-20 %) | 21.05 ms (-24 %) |
| no OPcache | `product` | 29.22 ms | 23.62 ms (-19 %) | 21.73 ms (-26 %) |
| no OPcache | `list` | 34.50 ms | 28.68 ms (-17 %) | 26.86 ms (-22 %) |
| OPcache | `ping` | 0.86 ms | 0.71 ms (-18 %) | 0.59 ms (-31 %) |
| OPcache | `product` | 1.57 ms | 1.42 ms (-9 %) | 0.97 ms (-38 %) |
| OPcache | `list` | 6.75 ms | 6.45 ms (-4 %) | 5.97 ms (-12 %) |
| OPcache + preload | `ping` | 0.75 ms | 0.62 ms (-17 %) | 0.51 ms (-32 %) |
| OPcache + preload | `product` | 1.44 ms | 1.32 ms (-8 %) | 0.89 ms (-39 %) |
| OPcache + preload | `list` | 6.57 ms | 6.32 ms (-4 %) | 5.89 ms (-10 %) |
| OPcache + JIT | `ping` | 0.85 ms | 0.71 ms (-17 %) | 0.60 ms (-29 %) |
| OPcache + JIT | `product` | 1.47 ms | 1.34 ms (-8 %) | 0.95 ms (-35 %) |
| OPcache + JIT | `list` | 5.45 ms | 5.16 ms (-5 %) | 4.77 ms (-13 %) |
| OPcache + preload + JIT | `ping` | 0.76 ms | 0.65 ms (-15 %) | 0.53 ms (-31 %) |
| OPcache + preload + JIT | `product` | 1.36 ms | 1.26 ms (-7 %) | 0.89 ms (-35 %) |
| OPcache + preload + JIT | `list` | 5.19 ms | 5.03 ms (-3 %) | 4.73 ms (-9 %) |

All scenarios, peak heap and throughput: [`results/workstation/matrix-yaml-300.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/workstation/matrix-yaml-300.md)

</details>

<details>
<summary><b>Attribute schema (1000 entities, 3002 types)</b>: CPU per request (p50) in every configuration</summary>

| configuration | scenario | `master` | this branch | + document cache |
|---|---|--:|--:|--:|
| no OPcache | `ping` | 105.20 ms | 55.50 ms (-47 %) | 54.09 ms (-49 %) |
| no OPcache | `attr-entity` | 105.38 ms | 56.57 ms (-46 %) | 54.76 ms (-48 %) |
| no OPcache | `attr-list` | 105.93 ms | 57.21 ms (-46 %) | 55.04 ms (-48 %) |
| OPcache | `ping` | 4.48 ms | 2.80 ms (-38 %) | 2.64 ms (-41 %) |
| OPcache | `attr-entity` | 4.96 ms | 3.29 ms (-34 %) | 2.90 ms (-42 %) |
| OPcache | `attr-list` | 6.07 ms | 4.29 ms (-29 %) | 3.94 ms (-35 %) |
| OPcache + preload | `ping` | 4.33 ms | 2.80 ms (-35 %) | 2.58 ms (-41 %) |
| OPcache + preload | `attr-entity` | 4.78 ms | 3.25 ms (-32 %) | 2.82 ms (-41 %) |
| OPcache + preload | `attr-list` | 6.13 ms | 4.40 ms (-28 %) | 4.00 ms (-35 %) |
| OPcache + JIT | `ping` | 4.32 ms | 2.77 ms (-36 %) | 2.57 ms (-40 %) |
| OPcache + JIT | `attr-entity` | 4.77 ms | 3.21 ms (-33 %) | 2.82 ms (-41 %) |
| OPcache + JIT | `attr-list` | 5.81 ms | 4.06 ms (-30 %) | 3.71 ms (-36 %) |
| OPcache + preload + JIT | `ping` | 4.37 ms | 2.80 ms (-36 %) | 2.63 ms (-40 %) |
| OPcache + preload + JIT | `attr-entity` | 4.78 ms | 3.19 ms (-33 %) | 2.85 ms (-40 %) |
| OPcache + preload + JIT | `attr-list` | 5.73 ms | 4.02 ms (-30 %) | 3.73 ms (-35 %) |

All scenarios, peak heap and throughput: [`results/workstation/matrix-attribute-1000.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/workstation/matrix-attribute-1000.md)

</details>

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
