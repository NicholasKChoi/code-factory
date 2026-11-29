# ENG-193 spec-gate report 4

Lint (`ticket-lint.py`): 0 errors, 4 warnings (review-only on criteria 1-4; prompt prose no test can run, so the reviewer-confirmed form is fine).

## Notes

- Both gaps from report 2 are closed: Scope now gives BLOCKER for a setup-caused skip and PASS (skip listed) or non-`blocked` for a permitted one, and puts setup and test in one `run.sh` command, setup first, in all three agents.
- Scope sites exist at `origin/main`: `agents/suite.md` Run step 3, `agents/acceptance-test.md` line 68, `agents/implementer.md` lines 83-87, `references/common.md` Tests. No `criticalPaths` entry matches, so `standard` risk holds. Items 1, 3 to 12, and 14 to 17 pass.

## Spec gaps

- Scope (`references/common.md`, stale statements of the setup-then-test sequence) - The ticket makes setup and test one `run.sh` command and lists `common.md` Tests as the site for the new rule. But `references/common.md` line 141 (Processes: the implementer "runs `commands.acceptanceSetup` when set, then that file alone") and line 224 (Tests, mutation step 3: setup is provisioned in the scratch through `run.sh`, a separate call from the test run) still describe setup and test as separate steps. The implementer and the mutation check read these lines, and separate calls lose the exports, which is the failure this ticket fixes. Proposed fix: add `references/common.md` Processes (the single-file spec run) and Tests mutation step 3 to Scope, each stating that setup and the spec run in one `run.sh` command, setup first. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
