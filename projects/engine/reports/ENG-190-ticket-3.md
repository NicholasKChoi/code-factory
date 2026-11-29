# ENG-190 ticket 3 (re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-190-babysit-green-skipped-required-check.md`

Summary: Bug, component commands, Risk high, depends on ENG-181, LOC about 35 (mostly prose, one test row). Folded all four spec-gate gaps:

- Unconditional call: after a babysitter GREEN, with `requireChecks` true, Mode `babysit` always makes the foreground `checks-evidence.sh` call (recorded head, 6-minute timeout) before `merge.sh run`. This replaces the "requiredChecks non-empty" prose condition, which the manager cannot evaluate. The wait's own exit 0 GREEN is unchanged. `requireChecks` false makes no call.
- Test: Scope now adds a row to `tests/acceptance/test_checks_evidence.py` for a required check `skipping` with a logged GREEN at the recorded head. Criterion 1 is now that script behavior, with a mutation that lets the logged GREEN shortcut a non-empty list.
- Fold list: added the Mode `babysit` "Exit 0: GREEN" and verdict "GREEN: as above" bullets, the Stale PR body bullet, and the `--in-flight` start bullet. Criterion 3 covers every site the `babysit GREEN` and `babysitter GREEN` search finds in `commands/manage.md`.
- "Existing tests" now states the rule: no test asserts command or doc wording.

Criteria 1 to 3 are tagged `(respec 1)`, and a Re-spec 1 section is appended. Diagram updated. Open questions: none. Overlap: none new. `ticket-lint.py --spec` is clean after naming the ENG-181-added files as new. Checked the `checks-evidence.sh` header and `test_checks_evidence.py` at the ENG-181 tip (534ed38).

Not run: no scratch checkout and no mutation run. The mutation criterion's test row does not exist yet, and `test_ci_wait.py` already covers the skipping exit 1.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-190-babysit-green-skipped-required-check.md
risk: high
questions: 0
