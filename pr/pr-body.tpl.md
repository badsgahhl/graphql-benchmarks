| Q             | A
| ------------- | ---
| Bug fix?      | no
| New feature?  | yes (opt-in document cache; options `definitions.generated_types_as_services` and `definitions.expose_types_config_parameter`)
| BC breaks?    | yes, with the defaults of this branch: commits 8 and 10 (each has an option that restores the old behaviour), minor ones in 3 and 7 — see "Breaking change?" of every commit and "Decision for the maintainers"
| Deprecations? | no
| Tests pass?   | yes (@@TESTS@@)
| Documented?   | yes (`docs/performance/index.md`, `UPGRADE.md`)
| Fixed tickets | –
| License       | MIT

## What this is

Performance work for two situations, measured before and after every step:

1. **Request path with PHP-FPM** (share-nothing, no worker-mode runner): every request boots the
   container, rebuilds the schema and parses the query again. A large part of a short request was
   spent on work that has nothing to do with the query.
2. **Compiling the container** of schemas declared with thousands of PHP attribute classes
   (types, inputs, enums, providers): time and peak memory of `cache:warmup`.

Each commit is one change with one outcome and can be reviewed (and reverted) on its own. The
test suite is green on every commit. The findings of four independent reviews, each run by a separate Claude agent (see "Review and
risk assessment"), are worked into the commit they belong to.

## Result, `master` → this branch

@@SUMMARY@@

Responses are byte-identical between `master` and this branch for every benchmark query, for the
full introspection result, for a set of failing requests (syntax, validation, variables, transport)
and for `graphql:dump-schema` / `graphql:debug`; the generated type classes are byte-identical too.

## How it was measured

Benchmark application and all scripts: **https://github.com/badsgahhl/graphql-benchmarks**
(Symfony 7.4, nginx → PHP-FPM 8.4 over a unix socket, `pm = static`, 4 workers per variant).
All numbers in this description are from a workstation: Intel i7-13700K (8 performance + 8 efficiency
cores), WSL2 with 24 vCPU, Docker Engine, no other load. Result files:
[`results/workstation/`](https://github.com/badsgahhl/graphql-benchmarks/tree/main/results/workstation).
The same runs on a 4 vCPU cloud VM, where the work was done first, are in `results/`: the relative
changes agree, except a smaller CPU gain of the attribute schema on the workstation (-28 to -37 % instead
of -37 to -46 %). Profiles and memory timelines quoted under "Observation" are from that first round.

- **Request path**: sequential keep-alive requests, both variants interleaved in chunks of 20;
  CPU time (`getrusage`) and peak heap are measured in-process. A/A noise is about ±1 %.
  Two schemas: *YAML* (catalog + 300 filler types, 85 root fields) and *attribute*
  (1000 entities = 4002 attribute classes = 3002 types, 2001 root query fields).
  Unless stated otherwise: OPcache on, `validate_timestamps=0`, no preloading, no JIT.
- **Compile**: cold `cache:warmup` of the attribute schema in a fresh PHP process per round
  (5 rounds, median), empty cache directory, OPcache off. A/A noise of the wall time is about 1 %
  (and visible in the steps that do not touch the compile path); heap numbers are deterministic.
- **Per commit**: `scripts/ladder.py` runs every commit against its parent, so "baseline" in the
  sections below is always the parent commit, not `master`.

## Commits

@@COMMIT_LIST@@

@@COMMITS@@

@@SECTION:matrix@@
@@SECTION:coldstart@@
@@SECTION:shop@@
@@SECTION:regression@@
@@SECTION:review@@
@@SECTION:reset@@
@@SECTION:decision@@
## Not covered

- Tests: every commit on PHP 8.3 / Symfony 7.4 / graphql-php 15.52, the last one also on PHP 8.1 /
  Symfony 6.4. phpstan (PHP 8.1, as in the CI of the repository) and php-cs-fixer are clean on every
  commit. Benchmarks: PHP 8.4 / Symfony 7.4 with the dependencies locked by the benchmark application.
  The code sticks to what the bundle already requires (PHP ≥ 8.1, Symfony 5.4 – 8), but the other
  combinations and the lowest dependencies were not run: CI of the repository has to say.
- Load generator, MariaDB and Memcached run on the same machine as PHP-FPM: throughput and latency are
  indications. CPU time and peak heap per request are measured in-process and are the numbers to compare.
- Long-running runtimes were not benchmarked. The bundle does not answer a second request there today,
  on `master` and on this branch alike (see the reset audit).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
