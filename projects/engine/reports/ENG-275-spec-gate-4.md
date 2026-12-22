# ENG-275 spec-gate report (4)

Read at `origin/main`. ENG-274 is not integrated and has no branch, so I read its ticket instead of its tip. No scratch checkout and no tests run. `ticket-lint.py` printed sibling-overlap warnings and one review-only warning, no errors.

The two gaps from report 2 are closed. Scope 3 now states the tests rule and names `test_plugin_callers.py` and the `test_required_checks_end_to_end.py` docstring and expected line. I re-searched the tests for `ci-wait`. The only hits are `test_automerge.py` (lines 196, 306, 340, 354), `test_babysit.py:99`, `test_ci_wait.py`, `test_plugin_callers.py:208`, `test_required_checks_end_to_end.py` (lines 1 and 17) and `test_run_pass.py:1655`. The rule covers all of them, and `test_run_pass.py` is rightly left alone because the resolver falls back to `.sh`.

## Notes

- Sibling-overlap warnings (ENG-269, 270, 273, 277, 278, 280, 281, 283, 289, 299). The shared files are `run-pass.py`, `merge.sh`, `babysit.py` and the test files. The edits here are name and comment wording, so the overlaps are mechanical and the rebase agent can resolve them.
- The `merge.sh` header edit is a comment in a file ENG-280 replaces with `merge.py`. ENG-280 does not depend on this ticket, so whichever lands second must carry the `ci-wait.py` wording. This is not a gap, because the text is one line.
- Scope 2 says the docstring keeps other scripts' names "as they read in the base", then writes `required-checks`. At this ticket's base, with ENG-274 landed, the header reads `required-checks.py`. The implementer should copy the header from the Depends-on tip. Criterion 8 is reviewer-read text, which is allowed.
- Criterion 4's "within a small margin of the bound" leaves the margin to the implementer. A test can pick a concrete margin, so I did not count it as a gap.
- Run-pass.py lines 30 and 90 name both `required-checks.sh` (ENG-274's edit) and `ci-wait.sh` (this ticket's edit). The two tickets touch the same lines, which a rebase resolves.
- Risk `standard` is right: `ci-wait.sh` is not in `criticalPaths`. Only `Merging stays gated` applies, and the script only runs `gh pr checks`.
- Items 15 and 17 hold. The unverified assumptions cover the happy path, the no-checks stderr line, the `--json` case and the SIGTERM kill. "Accepts both names" is a parser rule, and the only parser found is the `sed` in `checks-evidence.sh`. My grep of `scripts`, `bot`, `hooks`, `commands`, `agents`, `pipelines`, `references` and `templates` found no other reader of an `exited` line.
- Item 13: the base `ci-wait.sh` behavior (exits, bucket rules, `exec 3>&2`, the 124 mapping, messages) matches what Scope says to keep. `plugin.script_cmd` and its `.sh` fallback exist. `missing_models` and `test_this_repo_misses_no_model` give criterion 1's missing-model check, and the `loop` kind exists in `modelcheck.py`.

## Verdict

verdict: READY
