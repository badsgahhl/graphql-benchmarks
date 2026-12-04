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

Results are in [`results/`](results/), the summary is [below](#results). `WORKLOG.md` records what was
measured, changed and rejected, in order.

## Layout

| Path | Purpose |
|---|---|
| `app/` | The Symfony application under test: in-memory resolvers (no I/O), `/noop` route as framework floor |
| `app/src/Shop/`, `app/config/graphql-shop/` | Shop schema (`BENCH_SCHEMA=shop`): resolvers on MariaDB and Memcached, batched with `Deferred` |
| `app/bin/generate-schema.php` | YAML schema: a small catalog plus N generated filler types and resolvers |
| `app/bin/generate-attributes.php` | Attribute schema: N entities = 4N + 2 PHP attribute classes (type, enum, input, provider) |
| `app/bin/compile-bench.php`, `compile-probe.php` | Cold `cache:warmup` in a fresh process per round, with an in-process probe |
| `bundle/` | Checkouts of the bundle variants (not versioned, see `scripts/setup-bundle.sh`) |
| `docker/`, `docker-compose.yml` | PHP-FPM image (OPcache, APCu, excimer, pdo_mysql, memcached), FPM pool, nginx; one FPM service per variant; MariaDB and Memcached in the profile `shop` |
| `docker/mariadb/init.sql` | Schema and deterministic seed of the shop: 5 000 products, 2 000 customers, 30 000 reviews, 20 000 orders |
| `queries/`, `queries/shop/` | The GraphQL requests of the scenarios |
| `scripts/` | Benchmark drivers and report helpers (Python 3, standard library only) |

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
```

## Method

- **Metrics pass** (`bench.py`): sequential keep-alive requests, variants interleaved in chunks of 20.
  Wall time, CPU time (`getrusage`) and peak heap (`memory_get_peak_usage(false)`) are measured
  in-process and returned in `X-Bench-*` headers. An A/A run of this pass shows about +/-2 % noise.
- **Load pass** (`bench.py`): `wrk -t2 -c8`, median of the rounds. Load generator, nginx and FPM share
  the same cores, so absolute req/s are low and noisier than the metrics pass. Compare variants, not
  absolute numbers.
- **Compile** (`compile-bench.py`): every (variant, size, environment) runs in a throw-away container
  of the image with the variant's source mounted. Each round is a fresh PHP process on an empty
  cache directory, OPcache disabled unless `--php-ini` says otherwise. Reported: wall and CPU time,
  peak heap, peak RSS (`VmHWM`), size of the dumped container. A fingerprint of the generated type
  classes is compared between the variants.
- **Cold starts** (`coldstart.py`): fresh containers per run, nothing is requested before the
  measured first request; the variants are measured one after the other.
- Nothing else should run on the machine. Timing noise between two runs of the same variant is
  5-10 % on a shared VM, heap numbers are stable.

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

Measured on a 4 vCPU VM, PHP 8.4.x, Symfony 7.4, `baseline` = `19d06d30` (fork `master`),
`optimized` = `perf/fpm-high-throughput`. Raw numbers are the `.json` files next to each table.

| File | Content |
|---|---|
| `results/ladder-compile-1000.md` | Cold `cache:warmup`, 1000 entities, every commit of the branch |
| `results/ladder-runtime-*.md` | Request path, every commit against its parent (YAML and attribute schema) |
| `results/compile.md` | Cold `cache:warmup`, baseline vs optimized, 100 / 300 / 1000 entities, prod and dev |
| `results/full-*.md`, `results/size-*.md` | Request path incl. load pass, baseline / optimized / cached |

Cold `cache:warmup` of the attribute schema with 1000 entities (4002 attribute classes, 3002 types),
`prod`, OPcache off, median of 5 rounds:

| | wall | peak heap | peak RSS | dumped container |
|---|--:|--:|--:|--:|
| baseline | 12.47 s | 173.9 MiB | 231.9 MiB | 12.8 MiB |
| optimized | 2.77 s | 90.2 MiB | 141.7 MiB | 1.7 MiB |

The generated type classes are byte-identical (same fingerprint for every commit of the branch).
The summary of the request path, of the OPcache / preload / JIT matrix and of the cold starts is
added here when those runs are complete.
