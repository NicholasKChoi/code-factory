# ENG-275 spec-gate report (2)

Read at `origin/main`. ENG-274 is not integrated: the base still has `required-checks.sh`, and the ticket reads that port from its dependency branch. I did not read ENG-274's tip, so the ticket's statement that its port already repointed `ci-wait.sh`'s call line is unchecked. `ticket-lint.py` reported only sibling-overlap warnings and one review-only warning. I made no scratch checkout and ran no tests.

## Notes

- Sibling-overlap warnings (ENG-269, 270, 273, 277, 278, 280, 281, 283, 289, 299). The shared files are `run-pass.py`, `merge.sh`, `test_run_pass.py` and `test_automerge.py`. The ticket edits only name and wording text there, so the edits can run in parallel and conflicts are mechanical. The shared file `checks-evidence.sh` is fine because ENG-276 depends on this ticket. Keep the edits minimal.
- The docstring criterion (lint's review-only warning) is on module-docstring text no test can run, so a reviewer may confirm it. No change needed.
- Risk `standard` is right: `ci-wait.sh` is not in `criticalPaths`, and the invariant is kept because the script runs only `gh pr checks`.
- Item 15: the unverified assumptions cover the happy path, the no-checks stderr line, the `--json` case and the kill on the bound.
- Item 17: the ticket adds no rule exception. The "accepts both names" clause is a parser rule, and the Scope lists the one parser found.

## Spec gaps

- Scope 3 / Acceptance - `tests/acceptance/test_plugin_callers.py` line 208 (the `run-pass.py` `ci-wait` row) asserts the handoff item `#5: autoMerge.requiredChecks unreadable (ci-wait.sh)`. Scope 3 changes that item text to `ci-wait.py`, but the tests list omits this file and says "every other test keeps its assertions". An implementer would leave the row alone and it would fail, or would hunt for it. Fix: add `test_plugin_callers.py` (the `run-pass.py` ci-wait handoff expectation) to the tests Scope edits. Name its other `ci-wait` row (`babysit.py`, line 284) as one that needs no change. [mechanical]
- Scope 3 tests rule - "examples found at the base" plus "the implementer lists every test it edits" is a list of today's tests, not a rule. The docstring of `test_ci_wait.py` and the `test_required_checks_end_to_end.py` assertion at line 17 (`ci-wait.sh exited 1`) also name the script, and the ticket does not tie them to a rule. Fix: state the rule: every test assertion or fake that expects text printed by a changed script, or the script's old name, is updated to the new name. Name `test_plugin_callers.py` and `test_required_checks_end_to_end.py` (line 17 and the docstring) as examples. Keep the "no other assertion changes" bound. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
