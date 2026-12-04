# Reset audit: the bundle in a long-running runtime

PHP-FPM starts every request with a new kernel. A long-running runtime (Swoole, RoadRunner, a worker
mode) keeps one kernel and calls `reset()` on the services tagged `kernel.reset` before the next request:
`Kernel::boot()` does it when a booted kernel handles another main request.

This audit checks whether the bundle answers the second and every later request of such a process as a
fresh kernel would. It covers `master` (`19d06d30`) and the branch `perf/fpm-high-throughput`.
The benchmarks of this repository all run on PHP-FPM and are not affected.

## Results

The runs follow the benchmark runs; findings and outputs are added here.

## Files

| File | Content |
|---|---|
| `ServicesResetTest.php` | The audit tests. Each sends a sequence of requests to one kernel, with a reset in between, and compares every answer with the answer of a fresh kernel. Goes to `tests/Functional/Reset/` of the bundle. |
| `run.sh` | Runs the audit tests, or the whole functional suite of the bundle as a long-running process, against a copy of a checkout. |
| `long-running-patch.py` | What `--long-running` does to `tests/Functional/BaseTestCase.php`: a reset before every request, clients that keep their kernel. |
| `keep-declared-schemas.patch` | Experiment, not a fix: keeps the schema declarations over a reset. Used to see what is left once requests are answered again. |
| `results/` | Output of the runs below. |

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
