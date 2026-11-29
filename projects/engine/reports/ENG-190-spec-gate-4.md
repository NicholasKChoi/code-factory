# ENG-190 spec-gate 4

Base `origin/main` plus the ENG-181 tip (`eng-181-requirechecks-unrun-workflow`, read from its task checkout; not integrated). `ticket-lint.py` printed no errors or warnings. Re-spec 1 closes all four gaps of spec-gate-2.

Checked:
- Grounded scope: every `commands/manage.md` site the fold list names exists at the ENG-181 tip (Mode `babysit` "Exit 0", verdict "GREEN: as above", "On GREEN"; Auto-merge intro "Three callers", checks condition, Head pin; Stale PR body bullet; Rebases `--in-flight` and `start` bullet; open-PR pass step 2). So do `commands/init.md` line 96-97 ("else its file name"), the `docs/guide.md` babysitter row (line 285), and `tests/acceptance/test_checks_evidence.py` with `test_logged_green_does_not_shortcut_a_required_check` and the helpers `required`, `stub_gh`, `write_run_log`, `evidence`.
- Decision is script behavior: `scripts/checks-evidence.sh` counts a logged GREEN only with an empty required list at an unmoved head, otherwise runs `ci-wait.sh --factory --bound`. `ci-wait.sh` fails the run on `fail`, `cancel`, `skipping` (exit 1). The new `skipping` test row can fail (a mutant letting the GREEN shortcut a non-empty list qualifies it). The no-allow-rule claim for `required-checks.sh` matches the prose-only constraint.
- Unconditional call needs no list read by the manager; the Decline classes `checks-pending`, `checks-failed`, `no-head` already map every checks-evidence exit, and the denied-call paragraph already covers babysit's call.
- Risk high is right (Merging stays gated). Invariants, diagram, `On merge: none`, Unverified assumption, size (35 LOC), Open questions (none) are fine. No input-validation or throwaway overlap. No test asserts command or doc wording. No other doc states the file-name offer (`templates/REPO.md` says only "names of checks or workflows"); no doc outside the sites listed says a babysitter GREEN is sufficient evidence.

## Notes

- Criterion 1's second half (empty list, logged GREEN, no `gh pr checks` call) is already asserted by the existing `test_logged_green_does_not_shortcut_a_required_check` (`[]` subtest). Only the `ci` `skipping` case is new; the implementer should not duplicate the empty-list half.
- The wiring (Mode `babysit` calls `checks-evidence.sh` before `merge.sh run` after a babysitter GREEN) is reviewer-confirmed prose. The decision itself is script-tested, which is the move spec-gate-2 asked for; a script owning the wiring would need `merge.sh` changes the ticket puts out of scope.
- Decline line's detail sentence ("for the open-PR pass, the `checks-evidence.sh` output line") stays true but is narrower than the new caller; the implementer may widen it while folding.
- `agents/babysitter.md` "All required checks pass: GREEN" stays as is, per Out of scope.

## Verdict
verdict: READY
