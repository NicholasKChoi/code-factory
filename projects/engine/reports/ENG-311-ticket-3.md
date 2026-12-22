# ENG-311 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-311-code-repo-fails-outside-git-repo.md

Summary: Bug, scripts, Milestone none, Priority low, Risk standard, about 5 LOC (`scripts/code-repo.sh` only), Depends on none. I re-specced the ticket against origin/main 51ba727 and folded in all 5 spec-gate-2 gaps:
1. Dependencies. Scope now explains why `Depends on: none` is right. ENG-269, ENG-283 and ENG-295 are later ports that should depend on ENG-311, not the other way round. ENG-266 names `code-repo.sh` only as an entry in drive-loop.sh's required-file list and as the call its preflight runs before. It edits neither `code-repo.sh` nor any caller line this ticket relies on.
2. Criterion 2 now uses a `code-factory.repo` value that differs from the common-dir parent. The impossible "rev-parse would fail" clause is gone.
3. The header gains a `# Exit <n>: <trigger>` line above `set -euo pipefail`, in the same form as upgrade-plan.sh. A test parses `<n>` and compares it with the exit code of the failing run.
4. Scope names every caller, grouped by how it handles a failure. One test file covers four caller cases (`locate.sh`, `allow.sh`, `link.py` `code_repo`, `reconcile.py` `fetch_tip`), each run with the real script, and each fails at the base. `run-pass.py` is already covered by `test_run_pass.py` `test_a_failed_py_callee_is_named_by_its_sh_name`. The hook has no test harness, which Scope states.
5. `scripts/allow.sh`'s `root=$(dirname "$(git rev-parse ...)")` line is named and left unedited. Its next line runs `locate.sh` under `set -e`, so after the fix the run exits non-zero before `root` is used. ENG-267 ports that file.

**The old ticket was wrong about existing tests.** I applied the fix in a scratch checkout and ran the whole acceptance suite: 95/98 modules passed. Four tests in three modules fail because their fixtures call `lock.sh acquire` on a project outside any git repo and silently relied on the `.` output:
- `test_drive_end.py` `FooterTest`
- `test_drive_end_sweep.py` `SweepCase` (2 tests)
- `test_take_request.py` `TakeRequestCase`

All three modules pass at the base. New Scope item 5 sets the rule: those tests keep every assertion, and only their setup changes so the project path has a code repo. I also reproduced the bug at the base: the script prints `.` and exits 0. `locate.sh` then prints `./.claude/code-factory`, and `allow.sh <non-repo dir>` writes rules naming `/./.claude/code-factory`. With the fix, `allow.sh` exits 128 and writes nothing, and `link.code_repo` raises "the code repo cannot be located". Since the tests run real git, Unverified assumptions is now `none`.

Diagrams: none (single component, outside the control loop).

Open questions: none.

## Overlap and ordering (manager)
- Per the launch, ENG-311 keeps `Depends on: none`. The M7 ports should carry the dependency instead. Adding ENG-311 to ENG-269's Depends on covers ENG-283, ENG-289, ENG-295 and ENG-309 transitively, since they all depend on ENG-269. ENG-269's own ticket still says the port keeps the `.` fallback (Scope item 2, and a model "as it is"). It needs the re-spec that `reports/ENG-311-ticket-1.md` described.
- ENG-289 (lock port) and ENG-309 edit `test_drive_end_sweep.py` and `test_take_request.py`, which this ticket's fixture fixes also touch. The ENG-269 dependency orders them after ENG-311.
- ENG-266 (`tested`) is the only ticket that may run in parallel. The only file both tickets edit is `tests/acceptance/test_drive_end.py`: ENG-266 changes its classification tests, and ENG-311 changes only `FooterTest`'s setup. The hunks don't overlap, so whichever merges second needs at most a mechanical rebase.

## Lint
`ticket-lint.py --graph --spec`: 0 errors.
- I fixed three Invariants errors by dropping directory names from Scope item 6.
- The lint raised a `critical-path` error on `scripts/lock.sh`. The ticket only names it as a caller and does not edit it. Scope now calls it "the lock script" and states that the failure ends `acquire` before it opens the mutex, so no lease is touched. I made the same change for the checkout script.
- The `sibling-overlap` warnings that remain come from the read-only caller list spec-gate asked for (`drive-loop.sh`, `run-pass.py`, `allow.sh`, `upgrade-plan.sh`, and others). This ticket edits none of those files. The only files it edits are:
  - `scripts/code-repo.sh`
  - the new `tests/acceptance/test_code_repo.py`
  - the setup of three test files (`test_drive_end.py`, `test_drive_end_sweep.py`, `test_take_request.py`), whose overlaps are explained above.

Risk stays `standard`: no criticalPaths file is edited, and lock.sh's change in behavior is the fail-safe exit above.

## Proposed docs item
Title: `(docs) Document code-repo's resolution rules and failure exit`. Code: `scripts/code-repo.sh` (later `code-repo.py`), whose resolution order is `code-factory.repo` from the path's git config, else the parent of `git rev-parse --git-common-dir`. Claim to add: the script prints the code repo's main checkout. For a path outside a git repo, or a nonexistent path, it prints nothing on stdout and exits non-zero with git's message. No file in `docs/` or `README.md` names the script today.

Scratch checkout `ticket-ENG-311` was made from origin/main to run the suite with the trial fix. The fix was reverted, and the checkout is removed after this report.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-311-code-repo-fails-outside-git-repo.md
risk: standard
questions: 0
