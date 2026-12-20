# Worklog

Chronological notes of what was measured, changed and decided. Newest phase at the bottom.
Raw numbers live in `results/`; this file records context so nothing gets lost between runs.

## Phase 1 - request path with PHP-FPM (done)

- Setup: nginx -> PHP-FPM 8.4 (unix socket, static 4 workers) -> Symfony 7.4, schema from YAML with
  300 generated filler types. Variants: baseline (git worktree of 19d06d30), optimized, cached.
- Measurement pitfalls found and fixed before trusting numbers:
  - nginx `keepalive` + `fastcgi_keep_conn` towards FPM pinned workers -> 1 s latency outliers. Removed.
  - Sequential A/B passes showed up to 20 % A/A difference. Variants are now interleaved in chunks
    of 20 requests -> about +/-2 % A/A noise.
  - Anything else running on the box (composer, phpunit) distorts results. Benchmarks run alone.
- Profiling: excimer inside FPM (`BENCH_EXCIMER=1`), summaries with `scripts/profile.py` / `incl.py`.
- Changes (commit d9cb9433): static class map loader on boot, lazy solution locator, lazy field
  definitions, per-field micro paths, strict schema lookup, opt-in document cache.
- Result (300 types, default runtime): -5..-15 % CPU, -26..-38 % peak heap; with document cache
  -12..-37 % CPU. Details in README.md.
- Dead end worth remembering: caching the parsed document as node objects is slower than parsing
  (40 KB serialized for a 280 char query, token chain). Arrays via `AST::toArray` are ~8x faster.
- Not run: phpstan (package could not be installed here), PHP 8.1 / Symfony 5.4 + 6.4 matrix.
- Not pushed: no write access to overblog/GraphQLBundle. Commits exist locally + as patch file.

## Phase 2 - container compile time and memory with many attribute classes

Goal: reduce time and peak memory of building the Symfony container (cache warmup) when the
schema is declared with a large number of PHP attribute classes (types, inputs, enums, providers
with queries/mutations). Secondary: size of the dumped container and what it costs at runtime.

### Setup (2026-12-04)

- Repo moved: `origin` = fork badsgahhl/GraphQLBundle (push target), `upstream` = overblog (push
  URL disabled on purpose). No PR towards upstream; at most a PR inside the fork.
- Attribute schema generator: `app/bin/generate-attributes.php <entities>`. Per entity: 1 type
  (9 property fields + 1 method field, mix of explicit and guessed types, one docblock-guessed
  list), 1 PHP enum, 1 input, 1 provider (2 queries + 1 mutation, args guessed from type hints).
  N entities = 4N+2 classes = 3N+2 GraphQL types. Switched with `BENCH_SCHEMA=attribute`
  (`app/config/packages/graphql.php`). Verified with real queries + a mutation + introspection.
- Measurement: `scripts/compile-bench.py` -> throw-away container per (variant, N, env), bundle
  source mounted, `app/bin/compile-bench.php` runs a cold `cache:warmup` in a fresh PHP process per
  round with `app/bin/compile-probe.php` as auto_prepend (wall, CPU, PHP heap peak, VmHWM).
  OPcache is off in CLI, so this is the plain deploy / first dev request cost.
- Pitfall: the first version removed `var/cache` before measuring artifact sizes -> all 0. Fixed.

### Run 1 - starting point (prod, 3 rounds, median)

| entities | classes | variant | wall | peak heap | peak RSS | container PHP | type defs |
|---:|---:|---|---:|---:|---:|---:|---:|
| 100 | 402 | baseline | 0.54 s | 37.8 MiB | 66.6 MiB | 1.5 MiB | 0.9 MiB |
| 100 | 402 | optimized (phase 1) | 0.57 s | 37.1 MiB | 65.6 MiB | 1.5 MiB | 0.9 MiB |
| 300 | 1202 | baseline | 1.98 s | 65.8 MiB | 102.5 MiB | 4.0 MiB | 2.7 MiB |
| 300 | 1202 | optimized (phase 1) | 2.27 s | 63.7 MiB | 101.9 MiB | 4.1 MiB | 2.7 MiB |
| 1000 | 4002 | baseline | 10.82 s | 173.9 MiB | 232.1 MiB | 12.8 MiB | 9.0 MiB |
| 1000 | 4002 | optimized (phase 1) | 11.32 s | 167.0 MiB | 226.2 MiB | 13.0 MiB | 9.0 MiB |

Findings:
- Super-linear: 10x entities -> 20x time. Something is quadratic.
- Phase 1 made compilation 5-15 % SLOWER (regression to find and fix; suspects: schema hash
  serialisation in TypeGeneratorPass, service locator registration).
- Container PHP is 12.8 MiB at 1000 entities - check what is in there.

Suspects from reading the code (to be confirmed by profile):
- `MetadataParser::getGraphQLFieldsFromProviders` runs for EVERY `#[Type]` and walks ALL providers
  and ALL their methods, instantiating the attributes each time -> types x providers x methods.
- `getMetadatas()` is not memoised (attributes are re-instantiated on every call, several per class).
- `ClassesTypesMap::resolveType` is a linear scan per guessed type.
- `DocBlockTypeGuesser` builds a phpDocumentor context (tokenises the whole file) per guessed
  field, before it even checks that there is a doc comment.
- `preParse` sets the `classes_map` container parameter once per file.

### Profile of run 1 (baseline, 1000 entities, excimer 1 ms wall clock)

- 65 % `ConfigParserPass::process`, of which 55 % `MetadataParser::getGraphQLFieldsFromProviders`
  (confirmed: quadratic) and 5 % `DocBlockTypeGuesser`, 2.6 % `ClassesTypesMap::resolveType`.
- 27 % `CompileCacheWarmer::warmUp` - the types are generated TWICE by `cache:warmup` on an empty
  cache: once when the kernel boots with the fresh container, once by the command itself.
- 3 % all other compiler passes, 3 % container dump.
- The "+5-15 % slower" of the phase 1 state did not show up per phase in the profiles (each phase
  equal or faster). Most likely run order noise. TODO: A/A run with alternating order.

### Change 1 - attribute/annotation parser (MetadataParser, ClassesTypesMap, DocBlockTypeGuesser)

- Provider index: queries/mutations of all providers are read once and grouped by target type
  ("targets", "defaults" for the root types of the default schema, "always" for targets that are
  not a plain name because the original match is a loose `in_array`). A type only visits the
  providers that can contribute. Same loop body as before, so same fields, order and exceptions.
- Class level metadata are memoised (were instantiated 2-4x per class), plus the methods of
  providers. Deliberately NOT all members: that would keep ~60k attribute objects alive.
- `ClassesTypesMap` got a reverse index class => types (was a scan of the whole map per guess).
- `DocBlockTypeGuesser` checks for a doc comment first and keeps the phpDocumentor context of
  the current class (it tokenised the file once per guessed field).
- Caches are dropped in `finalize()`.
- Check: fingerprint (xxh128 over all generated type files) is identical to baseline for
  100/300/1000 entities. Bundle tests green.
- Result prod, 1000 entities: 11.4 s -> 4.6 s. 300: 2.0 s -> 1.8 s.

### Finding - "PhpFile::__toString 37 % exclusive" is file creation, not code generation

- Isolated timing (903 types): build 150 ms, toString 40 ms, write 330 ms on the container's
  overlay fs versus 6 ms on tmpfs. Raw test: 2000 x file_put_contents = 430 ms overlay, 10 ms shm.
  The profiler attributes the kernel time of file_put_contents($path, $object) to __toString.
- So one file per GraphQL type costs 0.2-0.4 ms each on overlayfs (docker build, dev containers),
  and it is paid twice in `cache:warmup`. On bind mounts (macOS) this is known to be far worse.
- Dead end avoided: no point in optimising the murtukov code generator for this.

### Change 2 - type generation (TypeGenerator, CompileCacheWarmer)

- `CompileCacheWarmer` compiles once per output directory and instance (second call in the same
  process is skipped while the directory exists). `SchemaCompiledEvent` is therefore dispatched
  once instead of twice by `cache:warmup`.
- `TypeGenerator::compile()` in write mode no longer wipes the directory first: a file is only
  written when its content differs, leftovers are removed afterwards (anything that is not a
  current type file or the class map; an empty schema still removes the directory). End state is
  the same as before, but an unchanged schema causes no file creation and keeps OPcache entries
  valid. Skipping the *build* of unchanged types by config hash was rejected: custom expression
  functions or builders can change the generated code without changing the type config.
- Tests added: tests/Generator/TypeGeneratorTest.php, tests/CacheWarmer/CompileCacheWarmerTest.php.
- Result prod: 1000 entities 4.6 s -> 3.76 s, 300 entities 1.83 s -> 0.97 s. 745 tests green.

### Memory timeline (new: `BENCH_COMPILE_MEMLOG`, `scripts/memlog.py`), 1000 entities, after change 2

| phase | heap at end | note |
|---|---:|---|
| load configuration | 25 M | |
| parse attributes | 81 M | +55 M: 4000 classes loaded (no OPcache in CLI), reflections, raw configs |
| process types config | 120 M peak, 74 M after | Symfony Config tree over all types at once |
| other compiler passes | 75-99 M | |
| dump container | 130 M | 13 MB of PHP source being built |
| load dumped container | 127 M | the 13 MB file is compiled by PHP |
| generate types | 158 M peak | ContainerBuilder is still alive here (local variable in Kernel::initializeContainer) |

- The types config exists three times while types are generated: in the builder's parameter bag,
  as a constant array of the dumped container, and as the processed copy of the generator.
- Dumped container at 300 entities: 4.17 MB, of which `overblog_graphql_types.config` 2.16 MB
  (52 %), `getOverblogGraphql_TypeResolverService` 0.5 MB, classes_map 0.15 MB, ~900 type factories.
- The parameter is only read by the TypeGenerator service at runtime. Size of the config at 300
  entities: var_export 1.43 MB, serialize 0.94 MB, deflate+base64 0.05 MB.
- dev (debug) adds `ContainerBuilderDebugDumpPass` = 13 % of the dev compile, mostly the XML
  dump of that same parameter, plus 4 % `resolveEnvPlaceholders` walking it.

### Change 3 - types config is no longer a parameter of the dumped container

- `PackTypesConfigPass` (TYPE_BEFORE_REMOVING, priority -250: after the bundle's and usual
  application passes, before the debug XML dump at -255) replaces the generator argument with
  `TypesConfigPacker::encode(serialize($config))` (deflate + base64, plain base64 without zlib)
  and removes the parameter. `TypeGenerator` accepts array|string and unpacks per compilation.
- Left untouched (parameter stays) when: `definitions.expose_types_config_parameter: true`, the
  config contains env placeholders (the dumper has to see them), another definition uses
  `%overblog_graphql_types.config%`, or the generator's first argument was customised.
- BC: code calling `getParameter('overblog_graphql_types.config')` at runtime now needs the
  switch (bundle test `InheritanceTest` does exactly that -> switch enabled in its config).
  `debug:container --parameter=overblog_graphql_types.config` no longer shows it either.
- Rejected alternatives: writing the config to a file from a compiler pass (side effects, breaks
  read-only/lint builds), static hand-over from pass to warmer (new failure mode when the warmer
  runs in a later process).
- Tests: TypesConfigPackerTest, PackTypesConfigPassTest, CompileCommandTest (runtime assertion).

### Run 2 - after changes 1-3 (3 rounds, median)

| entities | env | variant | wall | peak heap | peak RSS | container PHP |
|---:|---|---|---:|---:|---:|---:|
| 300 | prod | baseline | 1.79 s | 65.8 MiB | 102.6 MiB | 4.0 MiB |
| 300 | prod | optimized | 1.05 s | 54.3 MiB | 95.3 MiB | 2.1 MiB |
| 300 | dev | baseline | 2.54 s | 66.5 MiB | 106.5 MiB | 4.0 MiB |
| 300 | dev | optimized | 1.20 s | 55.0 MiB | 97.2 MiB | 2.1 MiB |
| 1000 | prod | baseline | 11.46 s | 173.9 MiB | 232.0 MiB | 12.8 MiB |
| 1000 | prod | optimized | 2.88 s | 130.5 MiB | 209.1 MiB | 6.3 MiB |
| 1000 | dev | baseline | 13.38 s | 175.2 MiB | 246.4 MiB | 12.8 MiB |
| 1000 | dev | optimized | 3.83 s | 131.3 MiB | 216.4 MiB | 6.3 MiB |

Run-to-run noise of the same variant is around +/-5-8 % with 3 rounds (300 prod optimized: 0.97 s
and 1.05 s in two runs). Use more rounds for the final table.

### Experiment - generated types without a service definition each

- Dumped container at 1000 entities after change 3: 6.3 MiB, almost all of it one private
  service + factory method + service locator entry per generated type (3002 of them).
- Throw-away patch (TypeGeneratorPass registering nothing): 1000 prod 2.88 s -> 2.62 s,
  peak heap 130.5 -> 120.2 MiB, container 6.3 -> 1.4 MiB, dev 3.83 s -> 2.73 s.
  => worth doing properly.

### Change 4 - generated types are created by a factory map instead of 3000 services

- `AbstractResolver::setSolutionsFactory(callable $factory, array $ids, array $options)`:
  alias => id map plus one factory; a solution is created on first access and then cached like
  any other solution. `TypeResolver::setGeneratedTypes(Closure $typeFactory, array $classes)`
  uses it with `TypeFactory::create($class)` (the factory itself is a service closure, so it is
  only instantiated with the first type).
- `TypeGeneratorPass` adds that single method call instead of one definition per type.
  `TypeTaggedServiceMappingPass` reads the alias map back (`getReservedAliases`) so that a
  generated type still wins over a tagged service with the same alias, as before.
- BC: generated types are no longer (private) services tagged `overblog_graphql.type`. Passes of
  an application that enumerate/modify these definitions will not find them any more.
  `graphql:debug`, `getSolutions()`, aliases and solution options (`id`, `aliases`, `alias`,
  `generated`) behave as before.
- Verified by hand on the attribute schema (host): queries, mutation, introspection,
  `graphql:debug`. 761 tests green. Dedicated unit tests for the new resolver API: TODO.

### Run 3 - after changes 1-4 (3 rounds, median)

| entities | env | variant | wall | peak heap | peak RSS | container PHP |
|---:|---|---|---:|---:|---:|---:|
| 300 | prod | baseline | 1.94 s | 65.8 MiB | 102.6 MiB | 4.0 MiB |
| 300 | prod | optimized | 0.87 s | 48.2 MiB | 92.0 MiB | 0.6 MiB |
| 300 | dev | baseline | 2.38 s | 66.5 MiB | - | 4.0 MiB |
| 300 | dev | optimized | 1.08 s | 48.8 MiB | - | 0.6 MiB |
| 1000 | prod | baseline | 11.80 s | 173.9 MiB | 232.2 MiB | 12.8 MiB |
| 1000 | prod | optimized | 2.83 s | 120.3 MiB | 193.1 MiB | 1.6 MiB |
| 1000 | dev | baseline | 12.76 s | 175.2 MiB | 246.3 MiB | 12.8 MiB |
| 1000 | dev | optimized | 2.76 s | 120.5 MiB | 195.1 MiB | 1.6 MiB |

Schema fingerprints identical between variants (300: 280a74a1, 1000: d81ff4f6).
Kernel boot on the host CLI without OPcache, 300 entities: 48-50 ms / 26.0 MiB peak ->
22-23 ms / 6.9 MiB peak (container file 4.17 MB -> 0.66 MB).

### Where the remaining time and memory go (1000 entities, prod, after change 4)

Profile (~3.1 s with profiler): `TypeGenerator::writeFile` 33 % (file creation on overlayfs, cold
directory), `TypeBuilder::build` 17.5 %, ConfigParserPass 25.7 % (processFile 16.7 %,
processConfiguration 5.6 %, `ClassesTypesMap::searchClassesMapBy` 3.2 %), dump 3 %.

Memory timeline: parse attributes ends at 74-80 M, process types config peaks at 118 M
(transient, now the global peak), other passes <= 99 M, dump 57-65 M, generate types 63 -> 112 M.

Isolated measurements on the host (PHP 8.3, no OPcache):
- Loading the 4002 attribute classes alone: 2.1 -> 30.7 M. ~29 M of every peak is plain class
  loading and cannot be avoided by a reflection based parser.
- Type generation alone (booted prod kernel, 11.6 M): unpacked types config +19.5 M, the two root
  types (2001 + 1000 fields) need a transient +12 M while they are built, and 15 M stay allocated
  afterwards: the parser cache of the ExpressionLanguage (default `ArrayAdapter`, 3002 entries,
  8.5 M of serialized nodes) - one entry per resolver expression, all of them unique.
- `Config\Processor::process(..., NORMALIZATION)` in `TypeGenerator::compile` is a no-op (no
  processors registered for that stage), so no extra copy there.

Plan for memory: (a) do not keep parsed expressions for the whole generation, (b) release type
configs while they are consumed by the generator, (c) process the types config through the
Symfony Config tree in chunks instead of all at once, then look at what holds 99 M in the passes.

### Finer memory timeline (probe now names the compiler pass), 1000 entities, after change 4

| phase | heap start | heap end | heap max |
|---|---:|---:|---:|
| parse attributes | 25.6 M | 80.3 M | 80.3 M |
| process types config | 73.5 M | 120.2 M | 120.2 M |
| ResolveParameterPlaceHoldersPass | 78.8 M | 74.8 M | 99.1 M (sampled) |
| dump container | 57.3 M | 62.3 M | 62.3 M |
| generate types | 66.1 M | 87.3 M | 112.5 M |

- Config tree over all types at once: raw + normalized + finalized copy alive together (+46 M).
- `ParameterBag::resolve()` (ResolveParameterPlaceHoldersPass) deep-copies every array parameter
  twice (`resolveValue`, then `unescapeValue`) while the old value is still referenced: +40 M for
  the 20 M types config. The 10 ms sampler only saw 99 M, the arithmetic says ~119 M. So even with
  the other phases fixed the peak would stay at ~119 M as long as the config is a parameter.
- Inside the bundle only `TypeGeneratorPass` reads `overblog_graphql_types.config`.

### Change 5 - the types config is never a container parameter (default)

- `ConfigParserPass::processConfiguration()` hands the types to the config tree in chunks of 100
  and releases the raw config of a chunk once it is processed. The pre-processing of the root node
  (relay, builders, named config, inheritance) still runs once over all types, then the tree is
  built with `new TypesConfiguration(false)` (no root `beforeNormalization`).
  Only done when every type is mapped to itself by the root node: string keys, no "-" in a key
  (key normalization looks at the other keys), no `name` attribute (re-keying, duplicate check),
  a single configuration. Anything else takes the old path. Result is asserted to be identical
  to the old path in tests (250 types + decorators + heirs, and the fallback shapes).
  Behaviour nuance: with several broken types the one reported first can differ (old: all
  normalization errors before any finalization error; new: first broken chunk).
- `ConfigParserPass::process()` gives the result straight to the generator definition, packed
  (`PackTypesConfigPass::pack($container, $config, false)`), and removes the parameter. Conditions:
  as in change 3, plus the config must not contain a single `%` (then parameter resolution and
  unescaping are the identity). With a `%` anywhere (placeholders, `%%`, "5 %") the config stays a
  parameter and `PackTypesConfigPass` packs it after resolution, as in change 3.
- `TypesConfigPacker`: packed form is now a list of independent chunks (100 types each, deflate +
  base64, joined by ","). `TypeGenerator` decodes one chunk at a time (`unpackChunks`), so the
  generator never holds the whole config either. `TypeGeneratorPass` takes the packed argument of
  the generator definition when the parameter is gone; the schema hash is computed from it.
- BC: `overblog_graphql_types.config` is not available to compiler passes any more by default
  (ParameterNotFoundException, not a silent empty array). `expose_types_config_parameter: true`
  brings back the previous behaviour in full (at the previous memory cost).
- Rejected: an object wrapper as parameter value (not copied by the bag, but every reader would
  get an object), setting the parameter only after the bag is resolved (still breaks early
  readers, more moving parts), moving ConfigParserPass behind the optimization passes.

### Changes 6-8 - small ones found on the way

- 6: `ExpressionLanguage` of the bundle: default parser cache is a bounded `ArrayAdapter`
  (256 entries, most recently used) instead of the unbounded default of the component: -15 M
  kept at the end of the generation at 1000 entities. A configured
  `overblog_graphql.cache_expression_language_parser` is used as is.
- 7: `ClassesTypesMap::searchClassesMapBy()` uses an index by kind (4 % of the compile: it scanned
  the whole map once per type to find its interfaces). Order of results unchanged, also after a
  type is overwritten (index rebuilt, test added).
- 8: `TypeBuilder::buildType()` keeps the parsed node of built-in scalar definitions ("String",
  "ID!", "[Int!]"...). First attempt (any definition, first 512) was wrong: the root type filled
  the cap with one-off definitions before the scalars showed up, +0.9 M for 30 ms. Scalars only:
  9 entries at 1000 entities, generation dry run 500-520 ms -> ~430 ms on the host.

Timeline after changes 5-8 (1000 entities, prod): parse attributes 80.0 M, process types config
max 86.3 M, passes 54-77 M, dump 67 M, generate types max 87.8 M. Peak 89-91 M.
What is left: ~29 M class loading, ~20 M raw config while parsing, the two root types
(2001 / 1000 fields) while they are generated.

### Run 4 - final (5 rounds, median) -> results/compile.md, results/compile.json

| entities | env | wall | peak heap | peak RSS | container PHP |
|---:|---|---:|---:|---:|---:|
| 100 | prod | 0.61 s -> 0.37 s (-40 %) | 37.8 -> 30.9 MiB (-18 %) | 66.6 -> 59.8 MiB | 1.5 -> 0.4 MiB |
| 100 | dev | 0.74 s -> 0.53 s (-28 %) | 37.1 -> 30.6 MiB (-17 %) | 68.8 -> 60.7 MiB | 1.5 -> 0.4 MiB |
| 300 | prod | 2.67 s -> 1.05 s (-61 %) | 65.8 -> 45.2 MiB (-31 %) | 102.5 -> 79.7 MiB | 4.0 -> 0.6 MiB |
| 300 | dev | 2.68 s -> 1.06 s (-60 %) | 66.5 -> 45.7 MiB (-31 %) | 106.7 -> 81.2 MiB | 4.0 -> 0.7 MiB |
| 1000 | prod | 11.64 s -> 2.37 s (-80 %) | 173.9 -> 90.2 MiB (-48 %) | 232.0 -> 141.6 MiB | 12.8 -> 1.7 MiB |
| 1000 | dev | 11.87 s -> 2.45 s (-79 %) | 175.2 -> 90.8 MiB (-48 %) | 246.4 -> 145.0 MiB | 12.8 -> 1.7 MiB |

Generated type files identical in every pair (fingerprints 8277110d, 280a74a1, d81ff4f6).
Timing noise between runs of the same variant stays at 5-10 % (300 prod baseline: 1.8-2.7 s over
the session, the machine is shared and file creation on overlayfs dominates). Heap numbers are
stable to 0.1 MiB.

### Dev rebuild after editing one attribute class (1000 entities, dev, warm cache dir, 5 rounds)

`sed` on the description of one field of `Entity5`, then `cache:warmup --env=dev`:

| variant | wall | peak heap | peak RSS |
|---|---:|---:|---:|
| baseline | 10.70 s | 216.6 MiB | 288.3 MiB |
| optimized | 1.54 s | 95.8 MiB | 149.7 MiB |

Checked on the host: only `Entity5Type.php` gets a new mtime, the change is in the file.

### Runtime re-check with all compile-time changes (FPM stack, YAML schema, 300 filler types)

`results/runtime-after-compile-changes.md`. Responses byte-identical for ping, product, list,
mutation across baseline / optimized / cached. CPU p50 vs baseline: noop -17 %, ping -17 %,
product -10 %, list -4 %, mutation -11 % (phase 1 alone: -10 / -15 / -7 / -5 / -7 %). Peak heap
per request unchanged (+/-2 KiB). Dumped container of that app: 328 K.

### State at the end of phase 2

- 805 tests, 2991 assertions, 8 skipped (same skips as before). php-cs-fixer clean.
- Not run: phpstan (not installable here), PHP 8.1 and Symfony 5.4 / 6.4 / 8 (only PHP 8.3 / 8.4
  with Symfony 7.4). Code avoids syntax newer than 8.1; `ArrayAdapter` max items needs
  symfony/cache >= 5.1 (framework-bundle 5.4 requires >= 5.2).
- Open ideas, not done: index for the union member search (O(unions x types)), streaming the root
  types while generating, an attribute scan cache between builds (would remove the 29 M class
  loading and most of the parse time for unchanged files; needs an invalidation design).

## Phase 3 - branch rebuilt, reviewed, measured like production (2026-12-04)

### Branch rebuilt: one commit per outcome

`perf/fpm-high-throughput` is 11 code commits + docs on `19d06d30` (`c01` .. `c11` in
`results/ladder-steps.json`). Four independent reviews, each by a separate Claude agent (request path, document
cache, container compilation, upgrade risk), ran against it; their findings are fixed inside the commit they belong
to, not on top. Every commit is green on its own (803 / 806 / 815 / 840 / 854 / 897 / 899 tests),
the final tree: 899 tests, 3445 assertions, php-cs-fixer clean.

Two defaults of the branch are breaking and have an option that restores the old behaviour:
`definitions.generated_types_as_services` (commit 8) and
`definitions.expose_types_config_parameter` (commit 10).

### Ladders on the rebuilt branch -> results/ladder-*.md

Compile, 1000 entities, prod: 12.49 s -> 2.72 s, peak heap 173.9 -> 90.3 MiB, RSS 231.7 -> 141.6 MiB,
container 12.8 -> 1.7 MiB. The steps that matter: c06 (attribute parser) 13.3 -> 4.5 s, c07 (type
generation) -> 2.9 s, c08 (no service per type) heap 167 -> 136 MiB and container 13.0 -> 8.3 MiB,
c10 (no types parameter) heap 137 -> 97 MiB and container -> 1.7 MiB, c11 -> 90 MiB.
c01-c05 scatter between 11.8 and 13.3 s without touching the compile path: timing noise.

Request path, master -> branch (CPU p50 / peak heap):

| schema | ping | entity / product | list | mutation |
|---|--:|--:|--:|--:|
| YAML, 300 filler types | -17 % / -37 % | -10 % / -30 % | -6 % / -26 % | -11 % / -38 % |
| attribute, 1000 entities | -46 % / -32 % | -44 % / -31 % | -37 % / -31 % | -43 % / -40 % |

Where it comes from on the attribute schema: c02 (compiled resolver maps) ping 6.44 -> 4.93 ms and
heap 15.1 -> 12.0 MiB, c03 (lazy fields) 4.86 -> 3.44 ms and heap -> 10.4 MiB. Everything after
c05 is within noise on the request path, as intended. Responses identical in every pair.

### The bundle's own tests as a regression check (new: scripts/baseline-tests.sh)

The 714 tests of `master`, unmodified, against the source of the branch
(`results/baseline-tests.txt`): 709 pass, 5 fail. All 5 are `InheritanceTest`, which reads the
container parameter `overblog_graphql_types.config` that commit 10 no longer sets by default. With
`expose_types_config_parameter: true` in that test app all 714 pass
(`results/baseline-tests-bc-option.txt`). No test of `master` notices the other breaking default
(types are no longer services).

`scripts/testcases-diff.py` boots the 37 test apps of the bundle with both sources: same generated
type classes, SDL, introspection and resolver registrations everywhere, 34 boot and 3 fail with the
same error on both sides (`results/testcases-diff.txt`).

### Shop scenarios: MariaDB + Memcached behind the resolvers (new: scripts/shop.py)

`BENCH_SCHEMA=shop`: the YAML schema plus 14 shop types (`app/config/graphql-shop`), resolvers in
`app/src/Shop` on MariaDB 11.8 (PDO) and Memcached (ext-memcached 3.3.0), nested lists batched with
`Deferred`. Seven scenarios (home, listing, product, search, account, cart-add, checkout), variables
change per request, plus a weighted `wrk` mix. Seed: 60 categories, 5 000 products, 2 000 customers,
30 000 reviews, 20 000 orders with 60 000 items; it loads in about 6 s.
First smoke test: all seven operations answer identically on baseline, optimized and cached.

### Runtime configurations (scripts/matrix.py) -> results/matrix-*.md

Question: do OPcache, preloading and the JIT already absorb what the branch gains? No.
CPU p50 per request, master -> branch -> branch + document cache:

| configuration | YAML `ping` | YAML `product` | YAML `list` | attribute `ping` | attribute `attr-list` |
|---|--:|--:|--:|--:|--:|
| no OPcache | 36.2 -> 27.9 ms | | | 166 -> 84 ms | 162 -> 83 ms |
| OPcache | 1.26 -> 1.05 -> 0.89 ms | 2.15 -> 1.95 -> 1.36 ms | 9.12 -> 8.67 -> 7.92 ms | 7.03 -> 4.21 -> 3.66 ms | 9.19 -> 6.17 -> 5.34 ms |
| OPcache + preload + JIT | 1.40 -> 1.16 -> 0.98 ms | | 6.96 -> 6.62 -> 6.24 ms | 6.06 -> 3.77 -> 3.23 ms | 9.50 -> 6.41 -> 5.47 ms |

- Relative gain is the same in all four OPcache configurations: YAML -2 .. -18 % CPU, attribute
  schema -32 .. -40 %. Peak heap -26 .. -39 % (YAML) and -31 .. -41 % (attribute), identical across the
  configurations: it is per-request data, not code.
- Preload and JIT move both variants by about the same amount. The JIT helps `list` (resolver loop),
  not the small documents.
- Throughput (wrk on the same cores, indication only): YAML +3 .. +22 %, attribute +27 .. +53 %.

### Compile variants -> results/compile*.md

| | master | branch |
|---|--:|--:|
| 100 entities, prod | 0.61 s, 37.8 MiB | 0.37 s, 31.0 MiB |
| 300 entities, prod | 2.02 s, 65.8 MiB | 0.90 s, 45.3 MiB |
| 1000 entities, prod | 13.12 s, 173.9 MiB | 2.71 s, 90.3 MiB |
| 1000 entities, prod, CLI OPcache with file cache | 11.65 s, 132.5 MiB | 2.21 s, 50.2 MiB |
| the same + JIT | 11.50 s | 2.72 s |
| 1000 entities, dev, after editing one attribute class | 12.92 s, 216.6 MiB, container 25.6 MiB | 1.87 s, 95.9 MiB, container 3.3 MiB |

The compile time on master grows faster than the schema (x 6.5 from 300 to 1000 entities), on the
branch about linearly (x 3). An opcode cache for the CLI takes 1.5 s off master and 0.5 s off the
branch; the JIT gives nothing on this path.

### Regression: HTTP and CLI (scripts/regression.py) -> results/regression-*.md

122 of 122 checks identical for the YAML schema and for the attribute schema (master, branch,
branch + document cache; every request three times).

### A measurement error found and fixed: opcache.file_update_protection

First cold start run: the warm requests of the branch after a start with an empty `var/cache`
looked twice as slow as on master (5.8 ms vs 2.6 ms). Cause: OPcache does not store a file younger
than 2 s (`opcache.file_update_protection`), every request compiles it again until then. The
requests of the branch are fast enough to all fall into those 2 s, the ones of master were not.
The same effect hit "requests 2-8" of whichever variant was asked first after `cache:warmup`.
`coldstart.py` now waits 3 s before the first request and before the warm phase (`--settle`), all
three cold start runs were repeated. Probe after the fix: master 14.2 ms right after the build,
2.3 ms from second 2 on; branch 5.8 ms, then 2.0 ms.

Checked for the other runs: in the matrix every GraphQL scenario starts more than 30 s after the
build (the `noop` passes come first). In the ladders the first GraphQL scenario can start about 1 s
after FPM is up, so up to the first second of its first round may fall into the window: under 10 %
of its 900 samples, on both sides of the pair, and the reported value is the median. Not repeated.

### Cold starts (scripts/coldstart.py, after the fix) -> results/coldstart-*.md

First request, master -> branch (wall, peak heap), median of 3 fresh containers:

| | attribute, 1000 entities | YAML, 300 types |
|---|--:|--:|
| empty `var/cache` | 9.6 s, 139 MiB -> 1.9 s, 58 MiB | 612 ms, 20.4 MiB -> 570 ms, 12.4 MiB |
| warmed cache, FPM just started | 446 ms, 84 MiB -> 228 ms, 30 MiB | 110 ms, 12.0 MiB -> 90 ms, 3.0 MiB |
| the same with `opcache.preload` | 159 ms, 32 MiB -> 151 ms, 29 MiB | not measured |

- 139 MiB for the first request on master is above PHP's default `memory_limit` (128M).
- Preloading takes over what the branch saves on a first request after a warmed start (loading and
  compiling files); the gain per warm request stays (-40 %).
- First requests of the other workers (requests 2-8) after a warmed start: 30 -> 14 ms (attribute).

### Reset audit (reset-audit/)

Last step: one kernel, many requests, `kernel.reset` in between, compared with a fresh kernel.
- As shipped (master and branch): the second request fails, `Request\Executor::reset()` drops the
  schema builders. In the bundle since v1.8.0.
- With an experiment patch that keeps the declarations: the functional suite passes as a
  long-running process, 5 audit tests still fail, the same on master and branch. Types outlive the
  request: `public` visibility is frozen by the first request (security relevant), by-name lookups
  are lost after a reset, a type shared by two schemas keeps the first schema's resolver map.
- The branch adds no request-dependent state.
- Not fixed in the performance branch: fixing only the first point turns an error into wrong
  answers. Findings, options and outputs: `reset-audit/README.md`.

Result files of earlier states of the branch moved to `results/archive/`.

### Shop scenarios measured -> results/shop.md

First full run stopped at the second configuration: `docker compose up --force-recreate` keeps the
anonymous volume of a recreated container, so MariaDB came back with the orders of the first
configuration and the seed check (60000 order items) never matched. Fixed with
`--renew-anon-volumes`; results are now written after every configuration. The equivalence pass
gives every variant its own empty cart for `cart-add` (the mutation answers with the cart).

OPcache + preload + JIT, 8 workers, master -> branch -> branch + document cache:
- CPU per request: -6 .. -10 %, with the document cache -20 .. -27 %. Wall -4 .. -9 %.
- Peak heap: -29 .. -41 %.
- Mix: 861 -> 927 -> 1038 req/s, p99 28.6 -> 26.8 -> 24.2 ms, no failed request.
- OPcache only: CPU -8 .. -11 %, mix 728 -> 784 -> 840 req/s.
- All 7 x 25 equivalence requests identical on the three variants, in both configurations.

Backends are 25 .. 65 % of the wall time (search: 3.2 of 4.9 ms). The gain of the request path
survives real I/O, smaller in relative terms than in the synthetic scenarios, as expected.

### Reset audit, last part: the benchmark application

`ShopRepository` kept its batch loaders and the category tree for the lifetime of the service, and
`IoStats` is static: correct on PHP-FPM, wrong when a kernel is kept. `ShopRepository` now implements
`ResetInterface` (loaders cleared, category tree dropped, counters zeroed). `app/bin/reset-check.php`
passes on baseline and optimized: 5 round trips, none when repeated in the same request, 5 again
after a reset. The image was rebuilt for this after all measurements; under FPM the method is never
called, and the seven shop operations still answer identically on the three variants.

## Phase 4 - re-check on a workstation (2026-12-06)

### Environment

- Windows 11 with WSL2 (Ubuntu 26.04, kernel 6.18), Docker Engine 29.1.3 inside the distro. Docker Desktop
  was switched off: its host network is not the network of the distro, a container with
  `network_mode: host` did not answer from the distro or from Windows.
- Intel i7-13700K (8 performance + 8 efficiency cores, 24 threads), 32 GiB; the WSL VM sees 24 vCPU and
  15 GiB. Tests and static analysis run in `php:8.x-cli` containers.

### Commits rewritten

Author and committer of the 12 commits of the branch are now the owner of the fork. Trees, author dates
and subjects are unchanged; the session trailer was dropped, `Co-Authored-By` kept.

### Two findings, fixed in the commit they belong to (fixup + autosquash)

1. c05: `ExecutorDocumentCacheTest::testQueryComplexityIsCheckedOnEveryRequest` failed with graphql-php
   15.51.0 and later (a fresh `composer install` takes 15.52.1). Since 15.51 graphql-php checks the
   complexity of the global `QueryComplexity` rule in a step of its own after validation and no longer
   hands the variables to that rule, so `getRawVariableValues()` stays empty. The limit itself still
   applies, with and without the document cache: the rest of the test is unchanged and passes. The
   assertion on the internal state was removed. With 15.50.0 the original suite passed.
2. phpstan, PHP 8.1 as in the CI of the repository: `master` 0 errors, the branch 54 (11 in `src/`,
   43 in `tests/`), in c02, c03, c04, c05, c07, c08 and c10. Fixed with type information only (`@var`,
   `@return`, typed locals; `Executor::getPool()` returns nothing but a pool) and five
   `@phpstan-ignore-next-line`, each with its reason above it: two test members that are unused on
   purpose, a type name where the docblock of `GraphQLServices::getType()` asks for a class name, and two
   counters incremented by a closure. With PHP 8.3 and current dependencies `master` and the branch report
   the same 33 errors.

Every commit is green on PHP 8.3 / Symfony 7.4 / graphql-php 15.52.1, phpstan clean on PHP 8.1 /
Symfony 6.4, php-cs-fixer clean (716 / 739 / 757 / 764 / 803 / 806 / 815 / 840 / 854 / 897 / 899 / 899
tests). Final tree: 899 tests, 3452 assertions on PHP 8.3 and on PHP 8.1 (8 assertions added by the type
checks, 1 removed). The branch is now `408ecb76`; the commit ids here were updated with
`pr/update-shas.py`.

### Notes

- `docker compose up -d --build` builds the one image of the three FPM services three times at once;
  with Compose 5.8 two of the builds fail with "image already exists". `docker compose build fpm-baseline`
  first, then `up -d`.
- The benchmark image installs graphql-php 15.49.3 (`app/composer.lock`). The description of the pull
  request said 15.50, which no result file records; it now names the locked dependencies instead.

### Measurements on the workstation

All runs of `results/` again, on this machine, into `results/workstation/` (see the README there for the
conditions). The machine was otherwise idle, Windows power plan "High performance". Commands:
`scripts/compile-bench.py`, `matrix.py`, `coldstart.py`, `shop.py`, `ladder.py` with the arguments of the
cloud runs; for `compile-opcache-jit` the JIT settings (`opcache.jit=tracing`,
`opcache.jit_buffer_size=128M`) are an assumption, the cloud run did not record them.

- A/A (both sides on `master`): CPU per request -1 to +0 %, peak heap 0 %, wrk -2 to +1 %, compile -1 %.
  The cloud VM had about 2 % and 5 to 10 %.
- The workstation needs 30 to 40 % less time for the same work; only relative values are compared.
- Confirmed: compile path (ladder c00 -> c11: -85 % wall, 173.9 -> 89.2 MiB, container 12.8 -> 1.7 MiB),
  YAML request path (CPU -3 to -18 %, heap -26 to -38 %), runtime matrix (relative gain the same in all
  OPcache configurations, peak heap per request equal to the cloud in every cell), shop (preload + JIT:
  CPU -8 to -10 %, with the document cache -20 to -27 %), cold starts, regression 122/122 per schema.
- Smaller than in the cloud: CPU per request of the attribute schema, ladder c00 -> c11 -28 to -37 %
  (cloud -37 to -46 %), matrix with OPcache -29 to -38 % (cloud -33 to -40 %). Peak heap is the same.
  On the workstation ladder and matrix agree within 1 to 2 points, in the cloud they were up to 6 points
  apart.
- Peak heap of the compile ladder differs from the cloud from c08 on (c08 145.2 instead of 135.7 MiB,
  c09 140.4 / 136.5, c10 101.1 / 96.7, c11 89.2 / 90.3); c00 to c07 are equal, and every value is the
  same in all 5 rounds. The commits before the rewrite (c11 = `77c26d1d`, range up to `d6630410`) give exactly the same values
  on the workstation (`ladder-compile-1000-pre-rewrite.md`), so the fixups are not the cause. The
  difference comes from the environment; the PHP patch version of the cloud image was not recorded.

### Compile with the options of commits 8 and 10 set to the old behaviour

Question for the decision on the defaults: what is left of the compile gain if both options keep the
behaviour of `master` (`generated_types_as_services: true`, `expose_types_config_parameter: true`)?
`scripts/compile-bench.py` got `--variant-env NAME=KEY=VALUE[,...]` for the environment of one variant, and
`app/config/packages/graphql_bc_options.php` switches the two options by `BENCH_TYPES_AS_SERVICES` and
`BENCH_EXPOSE_TYPES_CONFIG`. 1000 entities, 5 rounds, `master` and the branch default in the same run
(`results/workstation/compile-bc-options.md`, power plan "Balanced"):

- `prod`, both options on the old behaviour: wall time -80 % against `master` (branch default -85 %),
  peak heap -4 % (default -49 %), dumped container 13.0 MiB (`master` 12.8 MiB, default 1.7 MiB).
  `dev`: -76 % wall, -4 % heap.
- Only `generated_types_as_services: true`: -82 % wall, -37 % heap, container 6.4 MiB.
  Only `expose_types_config_parameter: true`: -83 % wall, -25 % heap, container 8.3 MiB.
- The generated types are identical in all variants.

So with the old behaviour as default the compile time still drops by about 80 % (commits 6 and 7); the
lower memory and the small container come only with the two options.

## Phase 5 - branch rebased on master with pull request 1241 (2026-12-20)

Upstream merged pull request 1241 (resettable schemas) with a last commit that makes the generated type services
non-shared, which fixes the `public` finding of the reset audit for `resettable: true`. With the default
`resettable: false`, `master` now fails at the second request of a worker ("Type loader returns
different instance"): the kept schema holds the old type instances.

The branch was rebased on `233664ee` (local branch `p1-rebase` of the bundle). Conflicts in commits 2,
4, 8 and 10; the resolutions keep the reset behaviour of `master` (the reset audit gives the same
result as on `master`), `setSolutionsFactory()` of commit 8 is now `setSolutionsFromFactory()`. Fixed
in the commits they belong to: the type leak of commit 3 on PHP < 8.3, invalid documents stored by the
document cache without cached validation (commit 5), and the documentation of what commit 10 cannot
detect. The options of commits 8 and 10 now keep the old behaviour by default (opt-in with `false`);
the functional test apps run the opt-in paths, the inheritance app the defaults. Every commit: tests on
PHP 8.3, phpstan on PHP 8.1, php-cs-fixer clean; last commit also tested on PHP 8.1 (933 tests). The 744
tests of `master` pass unchanged against the branch.

`app/config/packages/graphql_bc_options.php` takes "0" for the opt-in now. Measurements in
`results/workstation-rebased/`, the machine was in use besides (A/A -1 to +1 %, compile -2 %):

- request path: YAML CPU -3 to -18 %, heap -26 to -37 %; attribute schema CPU -27 to -36 %, heap -31
  to -40 % (ladder c00 -> c11), as before the rebase
- `cache:warmup` at 4002 attribute classes, defaults: -80 % wall, heap -6 %, container 12.9 MiB
  (`master` 13.1 MiB); both options opted in: -84 %, heap -50 %, container 1.7 MiB
- shop with preload + JIT: CPU -6 to -9 %, with the document cache -17 to -25 %; mix +10 % / +16 %
- the heap of `master` itself grew with pull request 1241 (compile 179.4 instead of 173.9 MiB at 1000 entities)
