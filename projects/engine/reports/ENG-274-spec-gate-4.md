# ENG-274 spec gate (report 4)

Read at `origin/main`. ENG-264, ENG-266 and ENG-268 are integrated, so no dependency tip was needed. I read files and made no scratch checkout.

Lint: 0 errors. The warnings are sibling-overlap on `run-pass.py`, `/REPO.md` and `origin/main` strings, plus review-only on criterion 6.

## Notes

- Both gaps from report 2 are fixed. Scope marks the new file by path. Criterion 4 now states the exit-5 behavior per script: `ci-wait.sh` exits 5 with no gh call, and `checks-evidence.sh` exits 5 with a stdout line naming `autoMerge.requiredChecks`, with no gh call.
- Grounding checked at `origin/main`:
  - The call lines are `ci-wait.sh:54` and `checks-evidence.sh:38`, each with an `if !` failure branch.
  - The comment sites are `ci-wait.sh` lines 6 and 20, `checks-evidence.sh` lines 7 and 17, and `run-pass.py:30`.
  - The `.sh` has the heredoc body, a usage line, and exit 2 and exit 5 as the ticket describes.
  - `test_open_pr.py` and `test_run_pass.py` do not name `required-checks`. Criterion 5 only says that their `requiredChecks` cases keep passing, which stays true.
- Criterion 6 is review-only on header comments and a docstring. No test can run that text, so reviewer confirmation is acceptable. The deletion half is covered by the model test.
- Sibling-overlap is benign. The other tickets that touch `run-pass.py` edit other parts of it, and this ticket changes one name in a docstring.
- Throwaway work: the call-line edits are overwritten when ENG-275 and ENG-276 port the callers. That is the milestone's port recipe, and both depend on this ticket.
- Risk `standard` fits. The script is not in `criticalPaths` and its output is unchanged. The `Merging stays gated` invariant is named and respected.
- There are no open questions and no rule exceptions. Unverified assumptions `none` is right, because the change is stdlib file reading.
- No input-validation gap. The one argument is checked by hand and the value parsing is unchanged.

## Verdict
verdict: READY
