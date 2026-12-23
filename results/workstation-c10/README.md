# Item 10 alone on master (2026-12-23)

The option `definitions.expose_types_config_parameter` (commit 10, rebuilt on `master` `62f4f254` without
the earlier commits of the branch), against that `master`. `c10` keeps the default (`true`), `c10-optin` sets
it to `false`. Quiet machine (load 0.6 to 1.0).

| File | Content |
|---|---|
| `compile.md` | cold `cache:warmup`, 100, 300 and 1000 entities, `prod` and `dev`, 5 rounds, `master` twice (A/A) |
| `compile-1000-swapped.md` | 1000 entities, `prod`, 10 rounds, variants in reverse order |
| `memlog/` | heap sampled every 10 ms during one `prod` warmup per variant (`scripts/memlog.py`) |
| `runtime.md` | request path behind nginx + PHP-FPM with the option `false` against `master`, A/A and twice |

Result at 4002 classes, `prod`: peak heap -28 %, peak RSS -16 %, dumped container 13.1 -> 6.4 MiB, wall -7 %
(-9 % in the swapped run). With the default nothing changes. Request path: CPU -2 to -4 % on the attribute
schema, unchanged on the YAML schema, peak heap unchanged.

The FPM image predates `app/config/packages/graphql_bc_options.php`: `docker-compose.yml` mounts it into
`fpm-optimized`. A first request run without that mount did not apply the option and was discarded; the
dumped container of `fpm-optimized` was checked (14 -> 6.5 MiB, no `overblog_graphql_types.config` left).
