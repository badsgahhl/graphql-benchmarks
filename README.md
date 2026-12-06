# graphql-benchmarks

Benchmarks of [overblog/GraphQLBundle](https://github.com/overblog/GraphQLBundle) in a small Symfony
application, in a classic share-nothing setup: nginx -> PHP-FPM 8.4 (unix socket, `pm = static`) ->
Symfony 7.4. No application server or worker-mode runner is involved, so every request pays the
full bootstrap.

The repository compares two checkouts of the bundle, `baseline` and `optimized`, and was built to
measure the branch `perf/fpm-high-throughput` of
[badsgahhl/GraphQLBundle](https://github.com/badsgahhl/GraphQLBundle) against its `master`.

| What | Script | Question |
|---|---|---|
| Request path | `scripts/bench.py` | CPU, peak memory and throughput per request, variants interleaved |
| Runtime matrix | `scripts/matrix.py` | Is the difference still there with OPcache, preloading and the JIT? |
| Cold starts | `scripts/coldstart.py` | First request with an empty `var/cache`, first requests after an FPM start |
| Container compile | `scripts/compile-bench.py` | Time and memory of a cold `cache:warmup` with thousands of attribute classes |
| Per-commit ladder | `scripts/ladder.py` | What does every single commit of a range change, compared with its parent? |
| Regression check | `scripts/regression.py` | Do all variants answer byte-identically (queries, errors, introspection, CLI)? |
| Test apps of the bundle | `scripts/testcases-diff.py` | Same generated types, SDL, introspection and resolvers for every test app of the bundle? |
| Test suite of the baseline | `scripts/baseline-tests.sh` | Do the unmodified tests of the baseline pass against the other source? |
| Shop scenarios | `scripts/shop.py` | What is left of the difference when resolvers wait for MariaDB and Memcached? |
| Reset audit | `reset-audit/run.sh` | Does one kernel that answers many requests answer like a fresh kernel? See [`reset-audit/`](reset-audit/) |

Results are in [`results/`](results/), the summary is [below](#results). `WORKLOG.md` records what was
measured, changed and rejected, in order.

## Layout

| Path | Purpose |
|---|---|
| `app/` | The Symfony application under test: in-memory resolvers (no I/O), `/noop` route as framework floor |
| `app/src/Shop/`, `app/config/graphql-shop/` | Shop schema (`BENCH_SCHEMA=shop`): resolvers on MariaDB and Memcached, batched with `Deferred` |
| `app/bin/reset-check.php` | Checks that the shop services keep nothing between two requests of one kernel |
| `app/bin/generate-schema.php` | YAML schema: a small catalog plus N generated filler types and resolvers |
| `app/bin/generate-attributes.php` | Attribute schema: N entities = 4N + 2 PHP attribute classes (type, enum, input, provider) |
| `app/bin/compile-bench.php`, `compile-probe.php` | Cold `cache:warmup` in a fresh process per round, with an in-process probe |
| `bundle/` | Checkouts of the bundle variants (not versioned, see `scripts/setup-bundle.sh`) |
| `docker/`, `docker-compose.yml` | PHP-FPM image (OPcache, APCu, excimer, pdo_mysql, memcached), FPM pool, nginx; one FPM service per variant; MariaDB and Memcached in the profile `shop` |
| `docker/mariadb/init.sql` | Schema and deterministic seed of the shop: 5 000 products, 2 000 customers, 30 000 reviews, 20 000 orders |
| `queries/`, `queries/shop/` | The GraphQL requests of the scenarios |
| `scripts/` | Benchmark drivers and report helpers (Python 3, standard library only) |
| `reset-audit/` | The bundle in a long-running runtime: audit tests, runner and findings |
| `pr/` | Generator of the pull request description from `results/` |

## Run

Requirements: Docker with compose, Python 3, [`wrk`](https://github.com/wg/wrk) for the load pass.

```bash
scripts/setup-bundle.sh              # bundle/baseline + bundle/optimized, see the script for the refs
docker compose up -d --build         # baseline :8081, optimized :8082, cached :8083
python3 scripts/regression.py        # all variants must answer identically
python3 scripts/bench.py --variants baseline=8081,optimized=8082,cached=8083 --rounds 3 --duration 8
```

`cached` is the optimized bundle with the opt-in document cache on APCu. Any directory can be used
instead of the checkouts: set `BASELINE_SRC` / `OPTIMIZED_SRC` (and `BUNDLE_BUILD_DIR` for the image)
in `.env`, see `.env.dist`.

Environment variables of `docker compose up`:

| Variable | Default | |
|---|---|---|
| `BENCH_SCHEMA` | `yaml` | `yaml` (catalog + filler types), `attribute` (generated attribute classes) or `shop` (`yaml` plus the shop types; needs `--profile shop`) |
| `BENCH_FILLER_TYPES` | 300 | Size of the YAML schema |
| `BENCH_ENTITIES` | 300 | Size of the attribute schema (N entities = 3N + 2 GraphQL types, 2N + 1 queries, N mutations) |
| `BENCH_FPM_CHILDREN` | 4 | `pm.max_children` |
| `BENCH_OPCACHE` | 1 | 0 disables OPcache |
| `BENCH_PRELOAD` | 0 | 1 preloads the Symfony container (`opcache.preload`) |
| `BENCH_JIT` | 0 | 1 enables the tracing JIT |
| `BENCH_WARMUP` | 1 | 0 starts with an empty `var/cache`: the first request builds the container |
| `BENCH_EXCIMER` | 0 | 1 records a sampling profile per request in `results/logs/excimer-<variant>.folded` |
| `SHOP_DB_PERSISTENT` | 0 | 1 keeps the database connection of an FPM worker open between requests |

The other benchmarks:

```bash
# runtime configurations: no OPcache, OPcache, + preload, + JIT
python3 scripts/matrix.py --schema yaml --out results/matrix-yaml
python3 scripts/matrix.py --schema attribute --entities 1000 --out results/matrix-attribute

# first requests: empty var/cache, and warmed cache with a freshly started FPM
python3 scripts/coldstart.py --schema attribute --entities 1000 --out results/coldstart-attribute

# cold cache:warmup of the attribute schema (no FPM involved)
python3 scripts/compile-bench.py --entities 100,300,1000 --envs prod,dev --rounds 5 --out results/compile
python3 scripts/compile-bench.py --entities 1000 --php-ini opcache.enable_cli=1,opcache.file_cache=/tmp --out results/compile-opcache
python3 scripts/compile-bench.py --entities 1000 --variants optimized --profile   # + excimer profile and memory timeline

# every commit of a branch against its parent
python3 scripts/ladder.py --repo bundle/optimized --range 19d06d30..HEAD --compile --runtime

# shop scenarios on MariaDB + Memcached: OPcache only, and OPcache + preload + JIT (8 FPM workers per variant)
python3 scripts/shop.py --out results/shop

# the bundle's own tests and test apps as a regression check (needs PHP and a checkout with dev dependencies)
scripts/baseline-tests.sh bundle/baseline bundle/optimized
python3 scripts/testcases-diff.py --dev bundle/optimized --baseline bundle/baseline --candidate bundle/optimized

# the bundle in a long-running runtime (needs PHP and a checkout with dev dependencies)
reset-audit/run.sh bundle/optimized bundle/optimized
```

## Method

- **Metrics pass** (`bench.py`): sequential keep-alive requests, variants interleaved in chunks of 20.
  Wall time, CPU time (`getrusage`) and peak heap (`memory_get_peak_usage(false)`) are measured
  in-process and returned in `X-Bench-*` headers. An A/A run of this pass shows about +/-1 % noise on
  the workstation (`results/workstation/aa-*.md`), about +/-2 % on the cloud VM.
- **Load pass** (`bench.py`): `wrk -t2 -c8`, median of the rounds. Load generator, nginx and FPM share
  the same cores, so absolute req/s are low and noisier than the metrics pass. Compare variants, not
  absolute numbers.
- **Compile** (`compile-bench.py`): every (variant, size, environment) runs in a throw-away container
  of the image with the variant's source mounted. Each round is a fresh PHP process on an empty
  cache directory, OPcache disabled unless `--php-ini` says otherwise. Reported: wall and CPU time,
  peak heap, peak RSS (`VmHWM`), size of the dumped container. A fingerprint of the generated type
  classes is compared between the variants.
- **Cold starts** (`coldstart.py`): fresh containers per run, nothing is requested before the
  measured first request; the variants are measured one after the other. The script waits 3 s before
  the first request and before the warm phase: OPcache does not store a file younger than
  `opcache.file_update_protection` (2 s) and compiles it for every request until then.
- Nothing else should run on the machine. Compile time noise between two runs of the same variant is
  about 1 % on the workstation and 5-10 % on a shared VM; heap numbers are stable on one machine.

Scenarios of the YAML schema: `noop` (plain Symfony controller), `ping` (`{ ping }`), `product`
(1 entity, ~65 resolved fields), `list` (50 entities with nested lists, ~2 800 resolved fields,
45 KiB response), `mutation` (input object + variables). Attribute schema: `attr-entity`,
`attr-list` (50 entities), `attr-mutation`.

### Shop scenarios

The scenarios above have no I/O on purpose: they show the cost of the bundle and nothing else. The
shop scenarios (`scripts/shop.py`) put that cost into proportion. The schema is the YAML schema plus
14 shop types; the resolvers read MariaDB 11.8 (PDO, prepared statements, one connection per request)
and Memcached (persistent connection per FPM worker), nested lists are batched with `Deferred`.

| Scenario | Operation | Backends |
|---|---|---|
| `home` | categories, top sellers, cart of the visitor (a third of the visitors is signed in) | Memcached (category tree, top sellers, cart), MariaDB for the products |
| `listing` | a page of 24 products of a category, four sort orders | MariaDB: page, count, categories batched |
| `product` | product, category path, 5 reviews with authors, 4 related products | MariaDB: 5 statements |
| `search` | products by name (`LIKE`), with count | MariaDB |
| `account` | the customer and their last 5 orders with items; three fields behind an `access` expression | MariaDB: 4 statements |
| `cart-add` | mutation, cart kept in Memcached | Memcached, MariaDB for the products |
| `checkout` | mutation: an order with 1-3 lines in one transaction | MariaDB: transaction with 4 statements |

The variables change with every request (the same sequence for every variant; products are drawn
log-uniformly, so a few of them get most of the traffic). Three passes per runtime configuration:
the responses of the variants are compared, then CPU time, time spent waiting for the backends
(`X-Bench-Io-Us`), round trips and peak heap are measured per scenario, then `wrk` drives a weighted
mix of all scenarios (`scripts/shop-mix.lua`: 30 % listing, 25 % product, 15 % home, 10 % search,
10 % account, 5 % cart-add, 5 % checkout) against one variant at a time.

The runtime configuration follows the usual recommendations for Symfony on FPM: warmed cache,
authoritative class map, OPcache with `validate_timestamps=0`, `opcache.preload` of the container,
tracing JIT, `pm = static`. MariaDB runs with `innodb_flush_log_at_trx_commit=2`, since the disk of
the benchmark machine is not the subject. Everything shares the same cores: compare the variants.

## Results

Measured on a workstation: Intel i7-13700K (8 performance + 8 efficiency cores), WSL2 with 24 vCPU and
15 GiB, Docker Engine, no other load; PHP 8.4.28, Symfony 7.4, graphql-php 15.49.3. `baseline` = `19d06d30`
(fork `master`), `optimized` = `perf/fpm-high-throughput` (`408ecb76`), `cached` = optimized with the
document cache on APCu. Raw numbers are the `.json` files next to each table in `results/workstation/`.

The same runs on a 4 vCPU cloud VM, where the work was done first, are in `results/`. The relative changes
agree, except the CPU gain of the attribute schema: -28 to -37 % on the workstation, -37 to -46 % on the
VM. Absolute times are not comparable between the two machines. `WORKLOG.md` has the history, including
the measurement errors that were found and fixed on the way.

| File | Content |
|---|---|
| `results/workstation/aa-*.md` | A/A runs (`master` on both sides): noise of the setup |
| `results/workstation/ladder-compile-1000.md` | Cold `cache:warmup`, 1000 entities, every commit of the branch (`-pre-rewrite`: the commits before the rewrite of phase 4, as a control) |
| `results/workstation/ladder-runtime-*.md` | Request path, every commit against its parent (YAML and attribute schema) |
| `results/workstation/compile*.md` | Cold `cache:warmup` for 100 / 300 / 1000 entities in prod and dev, with an opcode cache for the CLI, with the JIT, and after editing one class in dev |
| `results/workstation/matrix-*.md` | Request path under five runtime configurations: no OPcache, OPcache, + preload, + JIT, + both |
| `results/workstation/coldstart-*.md` | First requests with an empty `var/cache`, and with a warmed cache on a freshly started FPM |
| `results/workstation/shop.md` | Shop scenarios on MariaDB and Memcached |
| `results/workstation/regression-*.md`, `results/baseline-tests*.txt`, `results/testcases-diff.txt` | Regression checks against `master` |
| `reset-audit/` | Audit of the bundle in a long-running runtime, see its README |
| `results/*.md` | The same runs on the cloud VM |
| `results/archive/` | Runs against earlier states of the branch, kept for the worklog |

### Container compilation

Cold `cache:warmup` of the attribute schema, `prod`, OPcache off, median of 5 rounds (wall time, peak heap):

| entities | attribute classes | baseline | optimized |
|--:|--:|--:|--:|
| 100 | 402 | 0.41 s, 37.8 MiB | 0.24 s, 30.9 MiB |
| 300 | 1202 | 1.28 s, 65.8 MiB | 0.42 s, 44.5 MiB |
| 1000 | 4002 | 7.86 s, 173.9 MiB | 1.17 s, 89.2 MiB |

With 1000 entities the dumped container shrinks from 12.8 MiB to 1.7 MiB and the peak RSS from 233 MiB to
144 MiB. In `dev`, after editing one attribute class: 8.2 s and 217 MiB become 1.2 s and 95 MiB. The
generated type classes are byte-identical for every commit of the branch.

### Request path

CPU time per request (p50) and peak heap, baseline to optimized, OPcache on:

| schema | ping | entity / product | list | mutation |
|---|--:|--:|--:|--:|
| YAML, 300 filler types | -18 % / -37 % | -9 % / -30 % | -3 % / -26 % | -8 % / -38 % |
| attribute, 1000 entities (3002 types) | -36 % / -32 % | -32 % / -31 % | -28 % / -31 % | -37 % / -40 % |

### Runtime configurations

CPU time per request (p50), baseline, optimized, cached:

| configuration | YAML `product` | attribute `attr-entity` |
|---|--:|--:|
| no OPcache | 29.2, 23.6, 21.7 ms | 105.4, 56.6, 54.8 ms |
| OPcache | 1.57, 1.42, 0.97 ms | 4.96, 3.29, 2.90 ms |
| OPcache + preload | 1.44, 1.32, 0.89 ms | 4.78, 3.25, 2.82 ms |
| OPcache + JIT | 1.47, 1.34, 0.95 ms | 4.77, 3.21, 2.82 ms |
| OPcache + preload + JIT | 1.36, 1.26, 0.89 ms | 4.78, 3.19, 2.85 ms |

OPcache removes most of the absolute cost for every variant. The relative gain of the branch is about the
same in all four OPcache configurations, and so is the reduction of the peak heap (-26 to -39 % YAML,
-31 to -41 % attribute): preloading and the JIT do not replace the changes.

### Cold starts

Attribute schema with 1000 entities, first request (wall time, peak heap), baseline and optimized:

| | baseline | optimized |
|---|--:|--:|
| empty `var/cache` | 6.7 s, 139 MiB | 1.3 s, 56 MiB |
| warmed cache, FPM just started | 269 ms, 84 MiB | 147 ms, 30 MiB |
| warmed cache, FPM just started, `opcache.preload` | 104 ms, 32 MiB | 96 ms, 29 MiB |

OPcache does not store a file younger than `opcache.file_update_protection` (2 s): the script waits before
the first request and before the warm phase, otherwise the requests right after a build are compared with
requests that come later.

### Shop scenarios

MariaDB and Memcached behind the resolvers, 8 FPM workers per variant, OPcache + preload + JIT.
CPU time per request (p50) and the weighted traffic mix:

| | baseline | optimized | cached |
|---|--:|--:|--:|
| `home` | 2.40 ms | 2.21 ms (-8 %) | 1.87 ms (-22 %) |
| `listing` | 2.01 ms | 1.84 ms (-9 %) | 1.53 ms (-24 %) |
| `product` | 2.06 ms | 1.90 ms (-8 %) | 1.50 ms (-27 %) |
| `search` | 1.71 ms | 1.54 ms (-10 %) | 1.28 ms (-25 %) |
| `account` | 2.09 ms | 1.93 ms (-8 %) | 1.68 ms (-20 %) |
| `cart-add` | 1.50 ms | 1.37 ms (-9 %) | 1.11 ms (-26 %) |
| `checkout` | 1.71 ms | 1.57 ms (-8 %) | 1.34 ms (-21 %) |
| traffic mix, requests/s | 2251 | 2469 (+10 %) | 2695 (+20 %) |
| traffic mix, latency p99 | 9.6 ms | 8.7 ms | 8.3 ms |

Waiting for the backends is a quarter to two thirds of the wall time of these requests. Peak heap per
request: -29 to -40 %. No failed request in the mix, responses identical between the variants.

### Regression checks

- The 714 tests of `master`, unmodified, against the source of the branch: 701 pass, 8 are skipped, 5 fail because they
  read a container parameter that the branch no longer sets by default. With the option that restores it
  none fails (8 skipped).
- The 37 test apps of the bundle booted with both sources: same generated classes, SDL, introspection
  and resolver registrations.
- HTTP and CLI: 122 of 122 comparisons identical for the YAML schema and for the attribute schema.
- Every benchmark compares the response bodies of the variants: identical everywhere.
