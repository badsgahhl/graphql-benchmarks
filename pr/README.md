# PR description of the performance branch

The description of the pull request `perf/fpm-high-throughput` is generated from the result files, so
that no number in it is typed by hand.

| File | Content |
|---|---|
| `build_sections.py` | Writes the sections that are tables of `results/` into `pr_sections/` (`matrix.md`, `coldstart.md`, `shop.md`, `regression.md`). |
| `build_pr.py` | Assembles the description: `pr-body.tpl.md`, the per-commit texts of `pr_commits.py`, the per-commit tables from `results/ladder-*.json`, and `pr_sections/`. |
| `pr_commits.py` | Observation, hypothesis, change and breaking-change assessment of every commit. Keys are the ladder step names (`c01` = first commit). |
| `pr_notes.json` | Notes appended to single commits, and the id of the docs commit. |
| `pr_sections/*-note.md`, `review.md`, `reset.md`, `decision.md`, `regression.tpl.md` | Written by hand. They quote numbers of the runs in `results/`: check them when the runs are repeated. |
| `update-shas.py` | Takes over the new commit ids after the branch was rewritten without changing its trees. |

```sh
python3 pr/build_sections.py
python3 pr/build_pr.py --tests "899 tests, 3452 assertions" > pr-body.md
wc -m pr-body.md        # GitHub accepts 65536 characters
gh pr edit 1 --repo badsgahhl/GraphQLBundle --body-file pr-body.md
```

`PR_RESULTS=results/other-machine` in front of both scripts renders the description from the runs of
another directory (same file names as in `results/`).

After a rewrite of the branch (same subjects, same trees):

```sh
python3 pr/update-shas.py --repo /path/to/GraphQLBundle
```
