# Results on a workstation (2026-12-06)

The runs of [`results/`](../) again on a second machine, to check them. Same scripts and arguments,
bundle branch `408ecb76` (the commits after the rewrite of phase 4, see `WORKLOG.md`).

| | |
|---|---|
| CPU | Intel i7-13700K, 8 performance + 8 efficiency cores, 24 threads |
| Memory | 32 GiB; the WSL2 VM sees 24 vCPU and 15 GiB |
| System | Windows 11, WSL2 Ubuntu 26.04 (kernel 6.18), Docker Engine 29.1.3 inside the distro |
| Image | PHP 8.4.28 FPM, Symfony 7.4, graphql-php 15.49.3 (`app/composer.lock`) |
| Conditions | no other load, Windows power plan "High performance" |

Noise of the setup (`aa-*`, both sides on `master`): CPU per request -1 to +0 %, peak heap 0 %,
throughput -2 to +1 %, compile -1 %. Absolute times are not comparable with the cloud runs.

`ladder-compile-1000-pre-rewrite.*` is a control: the compile ladder of the commits before the rewrite
(c01 to c11 before the rewrite, c11 = `77c26d1d`).

`compile-bc-options.*`: the branch with the options of commits 8 and 10 set to the behaviour of `master`
(`old-c08`: `generated_types_as_services: true`, `old-c10`: `expose_types_config_parameter: true`,
`old-both`: both), switched by `app/config/packages/graphql_bc_options.php`. Measured later the same day
with the Windows power plan "Balanced": compare the variants of this file with each other, not with the
other files.
