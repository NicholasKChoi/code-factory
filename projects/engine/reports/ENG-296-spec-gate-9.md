# ENG-296 spec-gate report 9

Read at `origin/main` (fetched). `code-repo.sh` printed `/home/choin/git/code-factory`. `ticket-lint.py` exited 0 with warnings only. No scratch checkout was made.

Re-spec 3 closes the one gap in report 7. Scope item 3 now has negative mount rows (a longer path starting with `<dir>/.git`, `<dir>` itself, and a path that differs only by a space), plus a `git` stub that records its calls. The exit-3 criterion names both, so a prefix or substring match fails and a mount check run after the first git call fails.

## Notes

- Lint `sibling-overlap` with ENG-295 is unchanged from report 7. The shared `worktree:` line is handled by "edit whichever init-state file exists", and both tickets say so. Parallel is fine.
- Lint `code-search` on criteria 10 and 12 is a false positive. Criterion 10 is a test run plus a reader search. Criterion 12 is the pre-existing-tests rule plus lint.
- Base facts still match. `scripts/migrate-state.sh` is as the ticket describes it, including the `\040` decode and the exit-3 text. `scripts/init-state.sh` exists, so the ticket's "whichever exists" rule applies.
- The `.sh` runs `git reset -q` and `git config code-factory.repo` after the move, and `set -e` makes both fatal. The ticket's "no other `|| true` equivalent" keeps that. No test exercises it, and it is not a named hotspot.
- Every Review-focus candidate has a failing test: fail-closed order (per-call rows), admin-dir target (second-worktree test), mount check before git (call-recording stub), exit-3 output (seam test and in-process EBUSY), and rerun idempotence.

## Verdict
verdict: READY
