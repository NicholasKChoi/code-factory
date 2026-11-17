# ENG-078 implementer report 1

Ticket ENG-078, branch eng-078-auto-pull-main, tip 787f2aafb0c528a779d75378c93637e01c410715 (base origin/main 5b13349).
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-078-auto-pull-main

## Files
- scripts/pull-main.sh (new): guards (operation in progress, detached, wrong branch, tracked changes), fetch, then `merge --ff-only`.
- scripts/allow.sh: base rule `pull-main.sh *`; header "Always allowed" names pull-main.
- commands/manage.md run step 0.2: call and per-status handling, conditional on the REPO.md convention.
- commands/init.md: "base, always" bullet names pull-main.sh.
- commands/upgrade.md: lookup list, "other five" reworded to "other lookups", no-flag list, cost sentence.
- tests/acceptance/test_pull_main.py (new); tests/acceptance/test_allow_coverage.py: base-rules test gains a pull-main call (count 6 -> 7, other assertions unchanged).
- CHANGELOG.md Unreleased entry.

## Script contract
Stdout: `pulled <old12> -> <new12>`, `current <tip12>`, `skipped: <reason>` (wrong branch, detached HEAD, tracked changes, operation in progress, not fast-forwardable, fetch failed, pull failed). Exit 0 for all; 2 for bad args, invalid branch name, missing dir, unresolvable repo. Local main ahead of origin is reported `current`. Guards run before the fetch; the fetch updates only refs/remotes/origin/<base>. Revert is also treated as an operation in progress (extra marker).

## Tests
- test_pull_main: 17 cases (pulled, current, task-checkout path, factory-dir path, untracked ok, untracked overwrite skip with file kept, unfetchable origin, arg errors, nine guard rows generated from one table, each asserting status word, reason, and unchanged HEAD/status/diff/local branch refs/file). Full acceptance: 356 OK. bot unit: 74 OK (21 skipped, no discord.py).
- Invariant: skip leaves checkout byte-identical; ff only, no merge commit.

## Mutation checks (all undone)
Removing marker list: bisect, cherry_pick, merge, rebase rows fail; BISECT_LOG alone: skips_bisect fails; detached skip: skips_detached; branch check: skips_other_branch; tracked check: skips_modified_tracked and skips_staged; ff-ancestor check: skips_diverged; fetch skip: unfetchable_origin_skips; current line: current_changes_nothing. Merge/cherry-pick/rebase markers were mutated together, not individually.
Note: merge, rebase, and cherry-pick rows use hand-made git marker files (a real conflicted operation would also trip the tracked-changes guard and not isolate the guard); bisect is real.

## Doc claims
Header and manage.md text restate the ticket Scope; each is backed by pull-main.sh as written. CHANGELOG entry matches the diff.

## Build/lint
bash -n and shellcheck -S warning clean; py_compile OK. No codegen/build configured. No Bug, no pre-existing assertions edited. No pinned engine outputs.

## Not done / notes
- REPO.md On merge item (Conventions bullet rewrite) is for the manager on merge.
- Unverified assumptions added: none.
- Out-of-scope findings: none.

Status: needs_review
