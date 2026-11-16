# ENG-061: Pin the `qualified at <sha>` output wording of checks-evidence.sh in its acceptance test

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 0 (test code only in tests/acceptance/test_checks_evidence.py; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "(standalone chore) tests/acceptance/test_checks_evidence.py does not assert the `qualified at <sha>` output wording" (found by the ENG-056 tech-lead)

## Context

`commands/manage.md`, Open-PR pass step 3 (checks) and Auto-merge, Head pin, read the merge pin as "the
SHA after `qualified at`" in the one output line of `scripts/checks-evidence.sh` on exit 0. The script
prints that line in two places (logged babysit GREEN, and checks passed after `ci-wait.sh`), in
`checks-evidence.sh`. `tests/acceptance/test_checks_evidence.py` (`ChecksEvidenceDecisionTest.test_decisions`)
asserts only that stdout is one line containing the head SHA, so a wording change (or a swap of the
SHA for another value) keeps every test green while the pin silently breaks. The non-zero outcomes print
`not qualified at <sha>`, which contains the substring `qualified at`, so a pin reader that matches the
bare substring would also take a SHA from a declined PR; the test must keep the two apart.

No behavior changes: this adds assertions only.

## Scope

- Extraction rule (the test's own, stricter than manage.md's prose): a line is qualified only if it
  matches the anchored pattern `^#<pr>: qualified at (\S+)`, the script's contract of one output line
  on exit 0. manage.md's "the SHA after `qualified at`" is unanchored and would also match the
  `not qualified at <sha>` lines; the test must not use a bare substring match.
- `tests/acceptance/test_checks_evidence.py`, `ChecksEvidenceDecisionTest.test_decisions`: for each exit-0
  case (logged GREEN at the current head, and a `ci-wait.sh` pass in the call), assert the anchored
  pattern matches the output line and the capture group equals the head the stub `gh pr view` returned.
- Same table, each non-zero case (exit 3, and the `ci-wait.sh` failure): assert the anchored pattern does
  not match the line, and the line contains `not qualified at <head>`.
- Exit 124 is not in `test_decisions`; it is the separate
  `test_7_checks_pending_at_the_bound_exit_124_and_leave_no_process` (slow, uses the HANG stub). Add the
  same non-zero assertions there (no anchored match; contains `not qualified at <head>`).
- Prefer extending the existing table and helpers (a shared helper for the pattern) over a new copy of
  the setup (common.md, Tests).
- No change to `scripts/checks-evidence.sh` or `commands/manage.md`.

**Out of scope:** the script's wording, the pin logic in manage.md, other scripts' output tests.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) A test fails if the exit-0 line in either path (logged GREEN, checks passed) stops
      matching `^#<pr>: qualified at (\S+)` with the capture equal to the current head (for example the
      phrase is reworded, or another SHA is printed);
      checked by mutating the script's wording in a scratch checkout and seeing the test fail.
- [ ] (respec 1) A test fails if a non-zero outcome's line (exit 3, the `ci-wait.sh` failure, and exit
      124 in test_7) matches the anchored pattern or lacks `not qualified at <head>` (for example `not `
      dropped from `not qualified at`).
- [ ] Pre-existing tests keep their assertions; `scripts/checks-evidence.sh` and `commands/manage.md` are
      unchanged.
- [ ] `commands.acceptance` passes for `tests/acceptance/test_checks_evidence.py`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: "extracted the way manage.md's Head pin reads it" named no rule, and a bare substring match also matches `not qualified at`; exit 124 was not located (it is test_7, not in test_decisions).
- Changed: Scope states the anchored extraction rule, the exit-0 capture and non-zero no-match assertions, and names test_7 for exit 124; criteria 1 and 2 tagged.
- Stands: Context, Risk, On merge, and the no-code-change boundary.
