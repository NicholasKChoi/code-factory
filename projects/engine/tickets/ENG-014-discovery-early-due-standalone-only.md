# ENG-014: Test that only the standalone scanner can be due early for a new issue

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (test-only; one case in tests/acceptance/test_discovery.py, no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md standalone chore, from review 3 of ENG-002

## Context

`scripts/discovery.sh` `due` lets a scanner run before its interval only when it is `standalone` and
`new_issue` finds an open issue numbered above the `issue` watermark. The existing acceptance cases
cover that early-due path for `standalone` but never check that `docs` and `milestone` stay not due
under the same condition, so widening the early-due rule to another scanner would pass every test.

## Scope

- Add a case to `tests/acceptance/test_discovery.py` (`DiscoveryTest`), named for the behavior (only
  standalone is due early for a newer issue), with `gh` stubbed to report an open issue numbered above
  the `issue` watermark of each scanner under test. Reuse the existing helpers (`only`, `record`, `due`,
  `s.stub_gh`) and the `subTest` style of the neighbouring cases. Rows:
  - `milestone`: a recorded run inside its interval, `issue` watermark below the stubbed number. Not due.
  - `docs`: record the run, then advance origin/main (the pusher-clone pattern in
    `test_docs_waits_for_the_base_to_advance`), so docs is eligible on its sha check and stays not due
    only because the early-due rule excludes it. With an unchanged base the sha check alone makes docs
    not due and the row could not fail.
  - `standalone` (control): its own recorded run inside its interval and an `issue` watermark below the
    same stubbed number. Due, so the stub is shown to have an effect (`only` leaves one scanner enabled,
    so each row sets up its own).
- No change to `scripts/discovery.sh`. The case describes today's behavior.

**Out of scope:** any change to `discovery.sh` behavior, other scanners' interval handling, the
`new_issue` failure paths already covered.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] For `milestone` and `docs`, each with a recorded run inside its interval, an `issue` watermark
      below the stubbed issue number, and `gh` stubbed to that number, the scanner is not due. (respec 1)
- [ ] The `docs` row has an advanced base after its record, so its sha check passes. (respec 1)
- [ ] The `standalone` row, with its own recorded run and a watermark below the stubbed number, is due
      under the same stub. (respec 1)
- [ ] Mutation check: making a not-due scanner other than `standalone` due early for a newer issue makes
      the `milestone` row and the `docs` row each fail; the implementer runs this per scanner and
      records it in the report. (respec 1)
- [ ] Pre-existing tests keep their assertions.
- [ ] `commands.acceptance` passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the docs row kept an unchanged base, so its sha check made it not due whatever the early-due rule; the mutation criterion quoted code; the standalone control had no setup of its own.
- Changed: docs row advances the base after the record; mutation criterion restated as behavior and checked per scanner; standalone row has its own record and watermark.
- Stands: Context, no-change-to-`discovery.sh` scope, and the other criteria.
