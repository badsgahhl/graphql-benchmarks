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
