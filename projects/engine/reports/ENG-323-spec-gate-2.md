# ENG-323 spec-gate report 2

Read at branch eng-284-port-rebase (tip 6933ff67), since scripts/rebase.py is absent at origin/main.

## Checks

- Lint: the only errors are `scripts/rebase.py does not exist at origin/main` (two lines). The ticket already says the file exists only on the ENG-284 branch, so this is expected, not a gap.
- Grounded scope: `Rebase.list_prs` exists. Line 364 is `first_line(said + (prs or "exited non-zero"))`, as the ticket describes. The other fallbacks (line 568 `git rebase`, line 574 `push.py`) substitute rather than concatenate, so the ticket's claim holds.
- Existing tests: `gh_fails` in tests/acceptance/test_rebase.py (line 399) asserts only the exit code and scratch removal. `STUB_GH_FAIL` in test_rebase_model.py (line 165) is the same. The "no existing test depends on the text" claim is correct. Scope states the rule for existing tests.
- Criteria: all three are observable through the failure line, and a test can run them. The first fails at the base. None pins a stale number or list.
- Docs: grepping `.md` and `.py` files for `exited non-zero` and `gh pr list:` finds no statement of the glued form. Other hits are in pr.py, merge.py, gate.py and test_rebase.py:925, which are the push cause line and not this change. BACKLOG.md line 24 carries the follow-up entry. Removing it is the manager's job.
- Overlap: ENG-320 does not touch `list_prs`. It changes reconcile behavior and only mentions `gh pr list --json` in its assumptions. No throwaway work.
- Risk standard is fine: this is one failure-line wording change, with no `criticalPaths` symbol or strongModelTrigger.
- Type Bug, Milestone none: it corrects wrong output and adds no new behavior, so there is no owner decision. On merge `none` is well-formed. Unverified assumptions `none` is right: the gh stub in tests covers every case, and the change relies on no external behavior beyond exit code, stdout and stderr.

## Notes

- The third criterion (stderr and stdout both set) needs a gh stub that writes to both streams. The existing `gh_fails` stub writes only stderr. The implementer adds that stub in test_rebase.py.

No gaps.

## Verdict
verdict: READY
