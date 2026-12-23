# Item 7, first half, alone on master (2026-12-23)

Generating the types once per `cache:warmup` (the warmer change of commit 7) on top of `master`
`62f4f254`, against that `master`. Cold `cache:warmup`, quiet machine (load 1.1 to 1.3), PHP 8.4 CLI.

| File | Content |
|---|---|
| `compile.md` | 100, 300 and 1000 entities, `prod` and `dev`, 5 rounds, `master` twice (A/A) |
| `compile-1000-swapped.md` | 1000 entities only, 10 rounds, variants in reverse order |

Result: wall and CPU time of the warmup drop by 15 to 23 %; two runs of the same `master` build differ
by at most 4 %. Peak heap and RSS do not change.
