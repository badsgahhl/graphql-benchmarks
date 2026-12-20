# Results on the workstation, branch rebased on master with pull request 1241 (2026-12-20)

The branch rebased on `master` `233664ee` (which contains the merged pull request 1241 of the upstream repository), with the fixes of the
code review and with the two options of commits 8 and 10 keeping the old behaviour by default:
`p1-rebase` `f3d92888` in the bundle repository, ladder steps in `ladder-steps.json`. Same machine
and scripts as [`../workstation/`](../workstation/), Windows power plan "High performance".

**The machine was in use besides** (normal office work). The A/A runs at the end show how much that
mattered:

- `aa-yaml-300`: CPU per request -1 to +1 %, peak heap 0 %, throughput -2 to +1 %
- `aa-compile-1000`: -2 %
- the compile ladder (`ladder-compile-1000.md`) shows up to +16 % for the steps c01 to c05, which do
  not touch the compile path: read its wall times as indications, its heap and container sizes are exact.

Files:

| File | Content |
|---|---|
| `compile*.md` | `cache:warmup`, `master` against the branch with its defaults |
| `compile-optin.md` | the same, with the options of commits 8 and 10 set to `false` (opt-in), each and both |
| `compile-optin-steps.md` | commits 7 to 11 with the options opted in: what commits 8 to 11 do on their own |
| `ladder-*.md` | every commit against its parent, defaults |
| `matrix-*.md` | request path with OPcache and with OPcache + preload + JIT, including the document cache |
| `shop.md` | shop scenarios |
| `aa-*.md` | A/A runs, `master` on both sides |

Measured later for the small upstream pull requests, each commit alone on top of `master` `f643c712`:

| File | Content |
|---|---|
| `compile-c06-alone.md` | commit 6 (attribute metadata index) against `master` |
| `compile-c09-c11-alone.md` | commits 9 and 11 against `master`: use the heap and RSS columns only, the machine was busy (`master` took 11.0 s instead of about 8 s, single values vary by up to 40 %) |
| `memlog-c09-c11/` | heap sampled every 10 ms during one `cache:warmup` per variant, summarised with `scripts/memlog.py` |
