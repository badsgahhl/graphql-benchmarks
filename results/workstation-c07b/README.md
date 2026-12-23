# Item 7, second half, alone on master (2026-12-23)

Writing only the generated types that changed (the generator change of commit 7) on top of `master`
`62f4f254`, against that `master`. `pr-7a` is the first half (generating once per `cache:warmup`),
`7a+7b` both halves. Quiet machine (load 0.5 to 1.4), PHP 8.4 CLI, 5 rounds each, `master` twice (A/A).

| File | Scenario |
|---|---|
| `rebuild-about.md` | `dev`, existing cache, one attribute class edited, then `bin/console about`: the container is rebuilt and the mandatory warmers run once, as on the next request |
| `rebuild-warmup.md` | the same, but `cache:warmup` (on `master` it compiles the types twice) |
| `cold.md` | cold `cache:warmup`, to check that nothing gets slower |
| `rebuild-about-9p.md` | as `rebuild-about`, with `var/` on a Windows drive mounted into WSL2 (9p), a slow file system |

Result: the second half makes no measurable difference. Rebuild in `dev`: -1 to -3 % (A/A 0 %).
With `cache:warmup`: -4 % alone, and -22 % together with the first half against -19 % for the first
half alone. Cold warmup: +-1 %. On 9p the two `master` runs differ by 14 % and the change is within
that. Not measured: OPcache keeping unchanged type files after a rebuild.

`scripts/compile-bench.py` got `--command` (the console command of each round) and `--var-dir`
(`var/` of the app on a host directory) for these runs.
