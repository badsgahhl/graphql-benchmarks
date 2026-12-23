# Item 8 on top of item 2 (2026-12-23)

The option `definitions.generated_types_as_services` (commit 8), on top of item 2 (`c02`, its base), against
that base. `c08` keeps the default (`true`), `c08-optin` sets it to `false`
(`--variant-env c08-optin=BENCH_TYPES_AS_SERVICES=0`). Quiet machine (load 0.6 to 1.1).

| File | Content |
|---|---|
| `compile.md` | cold `cache:warmup`, 100, 300 and 1000 entities, `prod` and `dev`, 5 rounds, base twice (A/A) |
| `compile-1000-swapped.md` | 1000 entities, `prod`, 10 rounds, variants in reverse order, `master` for reference |
| `memlog/` | heap sampled every 10 ms during one `prod` warmup per variant (`scripts/memlog.py`) |
| `runtime.md` | request path behind nginx + PHP-FPM with the option `false` against the base, A/A and twice |

Result at 4002 classes, `prod`: peak heap -17 %, peak RSS -11 %, dumped container 12.9 -> 8.3 MiB, wall -4 %
(-8 % in the swapped run). With the default nothing changes. The request path does not change (+-2 %, as
the A/A run). For `runtime.md`, `docker-compose.yml` passes `OPTIMIZED_TYPES_AS_SERVICES` to `fpm-optimized`.

Correction (2026-12-23): the first version of `runtime.md` was measured with an FPM image that predates
`app/config/packages/graphql_bc_options.php`, so the option was not applied. `runtime.md` and
`runtime-*.json` are from a second run with the file mounted into `fpm-optimized`; the dumped container was
checked (14 -> 8.4 MiB, `setGeneratedTypes()` present). The result is the same: the request path does not
change (+-1 %).
