# ENG-016 spec gate 2

Verdict: READY

Checked at origin/main (after `git fetch origin`). All five gate-1 gaps are closed.

- Criterion 3 (the prefix check) can now fail at the base. Scope adds a helper whose wrapper prints a marker line and exits non-zero, so raw stderr reaches the output today. The criterion is a table over the audited calls and names them.
- "Names the git call" now has a checkable form: one `failed:` line holding the subcommand, no `failed: return 1`, and git's own stderr prefixed. The criterion covers the `clone` and `config code-factory.repo` rows.
- Scope picks one trap end state and says a handled `git_q ... || die` prints no `failed:` line.
- The CHANGELOG entry is in Scope and in a criterion. The header exit-code comment is stated as unchanged. I grepped the repo and no doc quotes the trap line.
- The `--stdin` pattern is pinned, and the pipefail case (only the `for-each-ref` end fails) is a criterion.

I read these at the base and they match the ticket:

- `git_q`, the ERR trap, `drop_origin_refs`, and the `for-each-ref | while` loop in `clone_into_tmp`.
- `is_dirty`, `untracked_hit`, `decide_reconcile`, the `symbolic-ref -q` reads in `reconcile`, `reconcile_and_fetch`, and `cmd_fetch`, and the `rev-parse --git-common-dir` in `cmd_convert`.
- `fail_git` in `tests/acceptance/test_checkout.py`.

The `git` calls in `scripts/checkout.sh` that are not under `git_q` are all in the audit or the probe list. I found no other call.

Other checks:

- Existing tests do not depend on the `failed:` text.
- No other open ticket touches `checkout.sh`.
- Risk is `low`. `checkout.sh` is not in `criticalPaths` and no `strongModelTriggers` item applies, since only error-path output changes.
- Invariants and On merge are `none`, which is correct.
- Unverified assumptions is `none`, which is correct because the harness uses real git.
- Open questions are `none`.
- Size is about 35 LOC.
- No diagram is needed.
- Input validation does not apply.

## Notes (non-blocking)

- Where `git_q` runs in a command substitution or a pipe subshell, `BASH_SUBSHELL > 0` suppresses the trap line, and the parent's trap then prints `BASH_COMMAND` for the whole assignment or pipeline. Two places do this: `sha=$(fetch_branch ...)` in `cmd_fetch`, and `git_q ... branch -D` inside the `while` in `clone_into_tmp`.
  - If the implementer reports from `git_q` itself, the output can show two `failed:` lines, or a `failed:` line that names the wrong subcommand.
  - The criteria require exactly one `failed:` line only for the `clone` and `config` rows. Adding a `fetch` row (a failing `fetch_branch`) would pin the case.
- Criterion 4's "treated as detached HEAD" can be checked through `log_git`: a `checkout -q <branch>` call appears when the `symbolic-ref` read fails.
