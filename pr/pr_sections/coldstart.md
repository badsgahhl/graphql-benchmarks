## Cold container, cold requests, warm requests

Fresh FPM containers per run, nothing is requested before the measured first request (`scripts/coldstart.py`,
median of 3 runs, OPcache on). "Empty `var/cache`": the first request compiles the container and generates
the types. "Warmed cache": `cache:warmup` ran, but OPcache, realpath cache and APCu are empty. Requests 2-8
are the first requests of the other FPM workers.

**Attribute schema (1000 entities), query `attr-entity`**

| | variant | first request | its peak heap | slowest of requests 2-8 | warm |
|---|---|--:|--:|--:|--:|
| empty `var/cache` | `master` | 9607 ms | 139.3 MiB | 329.0 ms | 10.55 ms |
| empty `var/cache` | this branch | 1944 ms (-80 %) | 57.8 MiB (-58 %) | 80.9 ms (-75 %) | 5.82 ms (-45 %) |
| warmed cache, FPM just started | `master` | 446 ms | 83.7 MiB | 30.0 ms | 9.78 ms |
| warmed cache, FPM just started | this branch | 228 ms (-49 %) | 30.2 MiB (-64 %) | 13.7 ms (-54 %) | 5.21 ms (-47 %) |

**Attribute schema (1000 entities), with `opcache.preload`**

| | variant | first request | its peak heap | slowest of requests 2-8 | warm |
|---|---|--:|--:|--:|--:|
| empty `var/cache` | `master` | 9461 ms | 139.3 MiB | 262.2 ms | 10.52 ms |
| empty `var/cache` | this branch | 1863 ms (-80 %) | 57.8 MiB (-58 %) | 75.5 ms (-71 %) | 6.25 ms (-41 %) |
| warmed cache, FPM just started | `master` | 159 ms | 32.1 MiB | 23.7 ms | 8.08 ms |
| warmed cache, FPM just started | this branch | 151 ms (-5 %) | 29.0 MiB (-10 %) | 13.0 ms (-45 %) | 4.87 ms (-40 %) |

What the cold starts show:

- **Empty `var/cache`** (a deployment without `cache:warmup`, or the first request after `cache:clear`): the
  first request of the attribute schema takes 9.6 s on `master` and 1.9 s on this branch, with 139 MiB and
  58 MiB of heap. On `master` that is above the default `memory_limit` of 128 MiB. Preloading changes
  nothing here: the time goes into compiling the container.
- **Warmed cache, FPM just started** (the normal case after a deployment or a pool restart): 446 ms and
  84 MiB on `master`, 228 ms and 30 MiB on this branch for the first request. With `opcache.preload`
  the first request is the same for both (159 ms and 151 ms): preloading takes over exactly the part that
  the branch saves there, loading and compiling files. The gain per request after that stays (-40 %).
- **Requests 2 to 8** are the first requests of the other workers. After a warmed start they cost 30 ms
  on `master` and 14 ms on this branch.
- With the YAML schema (300 types) the differences are smaller, as in the request path: first request
  after a warmed start 110 ms and 12.0 MiB on `master`, 90 ms and 3.0 MiB on this branch.

For anyone repeating this: OPcache does not store a file younger than `opcache.file_update_protection`
(2 s) and compiles it again for every request until then. The script waits 3 s before the first request
and before the warm phase. With an empty `var/cache`, requests 2 to 8 follow the build at once and fall
into those 2 s, as in such a deployment: up to 329 ms on `master`, up to 81 ms on this branch.

YAML schema and the document cache variant: [`results/coldstart-yaml-300.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/coldstart-yaml-300.md), [`coldstart-attribute-1000.md`](https://github.com/badsgahhl/graphql-benchmarks/blob/main/results/coldstart-attribute-1000.md).
