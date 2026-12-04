# Reset audit: the bundle in a long-running runtime

PHP-FPM starts every request with a new kernel. A long-running runtime (Swoole, RoadRunner, a worker
mode) keeps one kernel and calls `reset()` on the services tagged `kernel.reset` before the next request:
`Kernel::boot()` does it when a booted kernel handles another main request.

This audit checks whether the bundle answers the second and every later request of such a process as a
fresh kernel would. It covers `master` (`19d06d30`) and the branch `perf/fpm-high-throughput`.
The benchmarks of this repository all run on PHP-FPM and are not affected.

## Result in short

1. **As shipped, a second request is not answered.** `master` and the branch behave the same. This is in
   the bundle since v1.8.0 and is not caused by the branch.
2. **Keeping the schema declarations is not enough as a fix.** Requests are answered again, but three
   things then go wrong without an error. One of them is security relevant: the `public` option of a
   field is decided by the first request and applies to every later user.
3. **The branch adds no state that depends on a request.** With and without the experiment patch, the
   audit fails in the same places on `master` and on the branch.

Nothing was changed in the bundle for this. What to do about it is a decision for the maintainers (see
"Options").

## Runs

PHP 8.3.6, PHPUnit 10.5, Symfony 7.4. Outputs are in `results/`.

| Run | `master` | branch |
|---|---|---|
| Functional suite, unchanged (control) | 160 of 160 pass | 168 of 168 pass |
| Functional suite as a long-running process | 3 fail | 6 fail |
| Audit tests | 0 of 16 pass | 0 of 17 pass |
| Functional suite as a long-running process, with the experiment patch | 160 of 160 pass | 168 of 168 pass |
| Audit tests, with the experiment patch | 5 of 16 fail | 5 of 17 fail |

The audit has one sequence more on the branch: the test app of the document cache does not exist on
`master`. The 5 failures with the patch are the same tests with the same output on both.

## Finding 1: the schemas are lost with the first reset

`Request\Executor` is tagged `kernel.reset`, and its `reset()` empties `$schemas`. That array holds the
schema builders, which the container registers once when it creates the service (`addSchemaBuilder`).
Nothing registers them again, so every request after the first reset ends with

    RuntimeException: At least one schema should be declared.

- Every audit sequence fails at its second request.
- The functional suite of the bundle notices it only in the tests that send two requests to one kernel:
  3 on `master`, the same 3 plus 3 tests of the document cache on the branch.
- The tag was added in commit `66a474ed` (2025-05-27) and is part of v1.8.0, v1.9.0 and v1.10.0.
- `GraphQLCollectorResetTest` resets the services but sends no request afterwards.
- The upstream repository has an open issue (1242) and an open pull request (1241) on this. Only their
  titles were read for this audit, not their content.

## Finding 2: types outlive the request

`keep-declared-schemas.patch` keeps the builders over a reset. It also tells the type resolver the schema
of the request when a schema that is already built is asked again, and makes the profiler controller
leave the type resolver strict when it fails. The functional suite then passes as a long-running process.
The audit shows what remains:

| Audit test | Fresh kernel | Second request of a long-running kernel |
|---|---|---|
| `public: "@=isGranted('ROLE_ADMIN')"`, the admin, then a user | The user gets "Cannot query field privateData" | **The user gets the value of the field** |
| The same, a user, then the admin | The admin gets the value | The admin gets "Cannot query field privateData" |
| A type is used by name (`fragment F on User`) in a later request than the one that loaded it | Answer | `UnresolvableException`: Could not find type with alias "User" |
| The type `Query` is the query type of two schemas with different resolver maps | Each schema uses its own map | Both use the map of the schema that was asked first |

The cause is the same in all three cases. A type is created once per container and its fields are built
once, when the first request needs them. At that moment the `public` expressions are evaluated and the
resolver maps of the current schema are applied. `TypeResolver::reset()` empties only its lookup table of
aliases and names; the types stay, and so does the schema that refers to them
(`SchemaBuilder` keeps it in a static variable of the builder closure).

On PHP-FPM none of this matters: every request has its own types.

## Finding 3: state per service

Everything in `src/` that changes after construction, outside of the container build:

| Class | State | Reset | Assessment |
|---|---|---|---|
| `Request\Executor` | `$schemas`: builders, replaced by the built schemas | Emptied | Finding 1 |
| `Resolver\TypeResolver` | `$cache`: alias and name to type | Emptied | Finding 2: the types themselves stay loaded |
| `Resolver\TypeResolver` | `$currentSchemaName` | No | Set when a schema is built. A type that a later request loads is announced (`graphql.type_loaded`) with the schema built last, not with the schema of the request |
| `Resolver\TypeResolver` | `$ignoreUnresolvableException` | No | Stays on if the profiler controller throws while printing a schema |
| `Resolver\AbstractResolver` | Loaded solutions (types, query and mutation resolvers) | No | Fine for resolvers. For types see finding 2 |
| Type instances | Field map, result of the `public` filter, resolver map decoration | No | Finding 2 |
| `Definition\Builder\SchemaBuilder` | The built schema, in a static variable of the closure | No | Finding 2 |
| `DataCollector\GraphQLCollector` | `$batches`, `$data` | Yes | Correct |
| `EventListener\DebugListener` | Start time and memory | Overwritten by every request | Correct |
| `Resolver\ResolverMap` | Loaded map, memo of `isResolvable()` | No | Depends on configuration only |
| `Definition\GraphQLServices` | The three resolvers, fetched once (branch) | No | Container services, same lifetime |
| `Executor\Executor` | Document cache pool, rule split for introspection (branch) | No | Depends on configuration only |
| `Resolver\FieldResolver` | Accessor per class and field name (branch, static) | No | Depends on the class only; bounded by classes x fields |
| `Definition\LazyFields` | Original field closures (branch, `WeakMap`) | No | Freed with the type |
| `ExpressionLanguage` | Parsed expressions | No | Depends on the expression only; limited in size on the branch |
| graphql-php | `DocumentValidator` rules (query depth and complexity limits) | No | Set from configuration when the executor is created |

Read in the code, not exercised at run time: the static queue of graphql-php's `SyncPromise` after a
request that ends with an exception.

## The benchmark application itself

The shop example of this repository keeps caches of one request in a service: the batch loaders and the
category tree of `App\Shop\ShopRepository`, and the I/O counters of `App\Shop\IoStats`. On PHP-FPM they
end with the request. `ShopRepository` implements `ResetInterface` so that they also end with the request
when the kernel is kept. `app/bin/reset-check.php` checks it against MariaDB and Memcached: after a reset
the counters are at zero and the same work needs the same 5 round trips again, instead of none.

    BENCH_SCHEMA=shop docker compose --profile shop up -d
    docker compose exec -e BENCH_SCHEMA=shop fpm-optimized php bin/reset-check.php

The other services of the application hold no state (`Viewer` reads the request stack, `Database` and
`Cache` keep their connection).

## Options

| | What | Effect |
|---|---|---|
| A | Leave it | A long-running runtime fails loudly at the second request, as today. |
| B | Keep the declarations over a reset (the experiment patch) | Requests are answered, finding 2 becomes reachable. **Not recommended on its own**: an error turns into a wrong answer. |
| C | Reset drops the loaded types and the built schemas, and keeps the builders | Every request builds its types, as on PHP-FPM. Correct for all three cases of finding 2. Possible for types the bundle creates itself, which is the default on the branch (`generated_types_as_services: false`). Types that are services stay shared: with the old default every generated type, and always the types an application registers itself. |
| D | Keep the types, decide `public` and the resolver map per request | No rebuild per request, but a change to how fields are built and filtered. |

Recommended: C, as a change of its own after the performance branch. It changes behaviour that the
performance work does not touch, and upstream already has a pull request open on the topic.

## Files

| File | Content |
|---|---|
| `ServicesResetTest.php` | The audit tests. Each sends a sequence of requests to one kernel, with a reset in between, and compares every answer with the answer of a fresh kernel. Goes to `tests/Functional/Reset/` of the bundle. |
| `run.sh` | Runs the audit tests, or the whole functional suite of the bundle as a long-running process, against a copy of a checkout. |
| `long-running-patch.py` | What `--long-running` does to `tests/Functional/BaseTestCase.php`: a reset before every request, clients that keep their kernel. |
| `keep-declared-schemas.patch` | Experiment, not a fix: keeps the schema declarations over a reset. Used to see what is left once requests are answered again. Applies to `master` and to the branch. |
| `results/` | Output of the runs above. |

## Run

Needs PHP and a checkout of the bundle with its dev dependencies (`composer install`). Nothing is changed
in the checkouts.

```sh
# audit tests against a checkout
reset-audit/run.sh /path/to/GraphQLBundle /path/to/GraphQLBundle

# against another source tree (e.g. a worktree of master), with the dependencies of the first
reset-audit/run.sh /path/to/master-worktree /path/to/GraphQLBundle

# with the experiment patch
reset-audit/run.sh /path/to/GraphQLBundle /path/to/GraphQLBundle --patch reset-audit/keep-declared-schemas.patch

# the functional suite of the bundle as a long-running process
reset-audit/run.sh /path/to/GraphQLBundle /path/to/GraphQLBundle --long-running
```
