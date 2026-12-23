# Item 11 alone on the rebased master (2026-12-23)

Re-run of item 11 (bounded caches during type generation) for its pull request, after `master`
(`62f4f254`) took items 1, 6 and 9. Variant `pr-1263` is that branch as merged with `master`
(`38d1ac99`). Cold `cache:warmup`, quiet machine (load below 1.2), PHP 8.4 CLI.

| File | Content |
|---|---|
| `compile.md` | 100, 300 and 1000 entities, `prod` and `dev`, 5 rounds, `master` twice (A/A) |
| `compile-1000-swapped.md` | 1000 entities only, 10 rounds, variants in reverse order |
| `memlog/` | heap sampled every 10 ms during one `prod` warmup per variant (`scripts/memlog.py`) |

Result: the peak heap and peak RSS of the warmup do not change. The highest heap while generating
the types drops from 174.3 to 160.4 MiB, but the peak of the warmup is reached outside the type
generation. Wall time at 1000 entities was 2-8 % lower than the `master` runs in both runs, while the
same `master` build differed by up to 5 % between two runs.
