## Long-running runtimes: reset audit

Checked last, for `master` and for this branch: does one kernel that answers many requests, with the
services tagged `kernel.reset` reset in between, answer like a fresh kernel? Tests, runner and outputs:
[`reset-audit/`](https://github.com/badsgahhl/graphql-benchmarks/tree/main/reset-audit) in the benchmark
repository. **This branch changes nothing here**, and PHP-FPM is not affected.

| Run | `master` | this branch |
|---|---|---|
| Functional suite as a long-running process (reset before every request) | 3 of 160 fail | 6 of 168 fail |
| Audit tests (16 / 17 request sequences and checks) | none pass | none pass |
| The same two with an experiment patch that keeps the schema declarations | suite passes, 5 audit tests fail | suite passes, the same 5 fail |

<details>
<summary><b>Findings</b></summary>

1. **A second request is not answered** (`master` and branch, since v1.8.0). `Request\Executor::reset()`
   empties `$schemas`, which holds the schema builders the container registered once. Every request after
   the first reset ends with "At least one schema should be declared." The failing tests of the suite are
   those that send two requests to one kernel; the 3 more on this branch are new tests of the document
   cache. The upstream repository has an open issue and an open pull request on this (numbers 1242 and
   1241); only their titles were read.
2. **Keeping the declarations is not enough.** With the experiment patch requests are answered, and three
   things go wrong without an error, on `master` and on this branch alike:
   - `public: "@=isGranted('ROLE_ADMIN')"`: the first request decides. After a request of the admin, a
     user gets the value of the field. **Security relevant.**
   - A type used by its name (`fragment F on User`) in a later request than the one that loaded it:
     `UnresolvableException`.
   - A type shared by two schemas keeps the resolver map of the schema that was asked first.

   The cause is the same: a type is created once per container and builds its fields once.
   `TypeResolver::reset()` empties only its lookup table.
3. **This branch adds no state that depends on a request.** What it adds is listed with the rest in the
   audit: accessor kinds per class (`FieldResolver`), original field closures in a `WeakMap`, the three
   resolvers fetched once (`GraphQLServices`), the document cache pool. All of it depends on code and
   configuration only.

</details>

Not changed in this pull request on purpose: fixing only finding 1 would turn a loud error into a wrong
answer. A complete fix lets a reset drop the loaded types and built schemas and keep the builders, so that
every request builds its types as on PHP-FPM. Commit 8 makes that possible for generated types, because
they are no longer shared services by default. That is a change of its own.
