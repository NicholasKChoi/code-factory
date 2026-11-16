# ENG-050 implementer 2 (Rework 1)

Branch eng-050-stale-worktree-admin-dirs-fetch-gc, tip 60427709245ddb1e98ceca9ec319137cd0a19779, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-050-stale-worktree-admin-dirs-fetch-gc. Not pushed.

## Files
- scripts/checkout.sh: Stdout sentence replaced with the review's text verbatim (`cleanup:` is its own line kind, "at most one", not a kept reason).
- tests/acceptance/test_fetch_wording.py: scans inline spans containing `git` before `fetch` (incl. after `&&`) and lines inside fenced blocks (optional `$ ` prefix); asserts `--no-auto-maintenance` and that the text from `git` onward starts `git fetch`. Added a self-test of the scanner (fenced + prefixed inline + `checkout.sh fetch` excluded).
- tests/acceptance/test_discovery.py: `due` runs first (no hook), then the plain fetch (hook must fire).
- Ticket: Rework 1 boxes ticked.

## Tests
- test_fetch_wording.py: 2 pass. test_discovery.py: 11 pass. test_checkout.py (includes ScratchDocsTest): 159 pass. Full acceptance run not done (acceptance-gate owns it); bash -n, py_compile, shellcheck -S warning clean.

## Mutation checks (all undone)
- Added `git fetch origin` inside the fenced block at agents/babysitter.md:44: failed with `'--no-auto-maintenance' not found in 'git fetch origin'`. Reverted with git checkout.
- Removed `--no-auto-maintenance` from scripts/discovery.sh: test_due_fetches_without_starting_auto_gc failed with "due started auto gc". Reverted.

## Doc claims
- checkout.sh header: "clean prints `removed <path>` or `kept <path> (<reason>)` ... and at most one `cleanup: <text>` line for stale admin dirs (not a kept reason)"; true because report_stale_admin_dirs makes one printf (per review).

## Other
- No pre-existing assertion edited. No new unverified assumptions. Out-of-scope: none.

Status: needs_review
