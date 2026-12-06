## Cold container, cold requests, warm requests

Fresh FPM containers per run, nothing is requested before the measured first request (`scripts/coldstart.py`,
median of 3 runs, OPcache on). "Empty `var/cache`": the first request compiles the container and generates
the types. "Warmed cache": `cache:warmup` ran, but OPcache, realpath cache and APCu are empty. Requests 2-8
are the first requests of the other FPM workers.

**Attribute schema (1000 entities), query `attr-entity`**

| | variant | first request | its peak heap | slowest of requests 2-8 | warm |
|---|---|--:|--:|--:|--:|
| empty `var/cache` | `master` | 6719 ms | 139.3 MiB | 115.3 ms | 4.98 ms |
| empty `var/cache` | this branch | 1284 ms (-81 %) | 55.7 MiB (-60 %) | 45.2 ms (-61 %) | 3.32 ms (-33 %) |
| warmed cache, FPM just started | `master` | 269 ms | 83.7 MiB | 10.5 ms | 4.88 ms |
| warmed cache, FPM just started | this branch | 147 ms (-45 %) | 30.2 MiB (-64 %) | 7.3 ms (-30 %) | 3.25 ms (-33 %) |

**Attribute schema (1000 entities), with `opcache.preload`**

| | variant | first request | its peak heap | slowest of requests 2-8 | warm |
|---|---|--:|--:|--:|--:|
| empty `var/cache` | `master` | 6697 ms | 139.3 MiB | 142.6 ms | 4.97 ms |
| empty `var/cache` | this branch | 1280 ms (-81 %) | 55.7 MiB (-60 %) | 44.1 ms (-69 %) | 3.38 ms (-32 %) |
| warmed cache, FPM just started | `master` | 104 ms | 32.1 MiB | 10.6 ms | 4.58 ms |
| warmed cache, FPM just started | this branch | 96 ms (-8 %) | 29.0 MiB (-10 %) | 7.5 ms (-29 %) | 3.24 ms (-29 %) |

What the cold starts show:

- **Empty `var/cache`** (a deployment without `cache:warmup`, or the first request after `cache:clear`): the
  first request of the attribute schema takes 6.7 s on `master` and 1.3 s on this branch, with 139 MiB and
  56 MiB of heap. On `master` that is above the default `memory_limit` of 128 MiB. Preloading changes
  nothing here: the time goes into compiling the container.
- **Warmed cache, FPM just started** (the normal case after a deployment or a pool restart): 269 ms and
  84 MiB on `master`, 147 ms and 30 MiB on this branch for the first request. With `opcache.preload`
  the first request is about the same for both (104 ms and 96 ms): preloading takes over exactly the part
  that the branch saves there, loading and compiling files. The gain per request after that stays (-29 %).
- **Requests 2 to 8** are the first requests of the other workers. After a warmed start they cost 10.5 ms
  on `master` and 7.3 ms on this branch.
- With the YAML schema (300 types) the differences are smaller, as in the request path: first request
  after a warmed start 77 ms and 12.0 MiB on `master`, 63 ms and 3.0 MiB on this branch.

For anyone repeating this: OPcache does not store a file younger than `opcache.file_update_protection`
(2 s) and compiles it again for every request until then. The script waits 3 s before the first request
and before the warm phase. With an empty `var/cache`, requests 2 to 8 follow the build at once and fall
into those 2 s, as in such a deployment: up to 115 ms on `master`, up to 45 ms on this branch.

YAML schema and the document cache variant: [`results/workstation/coldstart-yaml-300.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/workstation/coldstart-yaml-300.md), [`coldstart-attribute-1000.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/workstation/coldstart-attribute-1000.md).
