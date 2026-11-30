# ENG-201 review (8)

Branch `eng-201-run-pass-lint-graph`, tip `9c16c546fde7cc3d3d86fde7fbdf47dd3108c65a`, base `origin/main`
(`bb62817`). Delta mode from the tip I bounced in review 6 (`4057bf95b51e692712fc1e08881aa7fe74e2fac0`). Delta:
one commit, `9c16c54`, `tests/acceptance/test_run_pass.py` (+11/-14). No production code changed.

## Blocking findings

None.

## Required fix from review 6

- tests/acceptance/test_run_pass.py:835 (add a shared re-spec setup helper): **landed**. The new
  `FakePluginCase.respec_written(self, risk="standard", **ticket)` (test_run_pass.py:827-832) sits beside
  `graph_lint`. It runs `self.row(status="draft")`, then `self.ticket(risk=risk, **ticket)` when ticket kwargs are
  given, then the spec-gate `needs_spec("x [mechanical]")` reply and the ticket `WRITTEN.format(risk=risk)` reply.
  All four tests call it (844, 861, 878, 891), and the diff touches none of their assertions.
- Setup equivalence, test by test:
  - 878 passes `risk="high", ttype="Bogus"`, which writes the same file as the old `self.ticket(risk="high", ttype="Bogus")`
    and the same `risk high` reply.
  - 891 passes `ttype="Bogus"`, which now writes `risk="standard"`. That equals `ticket_text`'s default
    (test_run_pass.py:139), so the file is unchanged.
  - 844 and 861 write no ticket file, as before.
- Mutation record refreshed: **yes**. Implementer report 7 holds the new rows and hash (below).

## Acceptance criteria

1. `--graph` after ticket WRITTEN: **pass**. This is unchanged since review 6 (run-pass.py `lint_ticket`). The test at
   842 still uses the `graph_lint` fake, and its row fails on 846.
2. `--graph` after Rework: **pass**. The code and the test at 849 are unchanged since review 6.
3. (respec 1) A risk mismatch wins over a lint error: **pass**. The test at 877 has the same file and reply as
   before (above). It uses the real lint, asserts both lint errors first (882-883), and its rows fail on 885, 887,
   and 888. The lint-first alternative fails on 888.
4. (respec 1) A matching risk with a lint error gives the `ticket-lint` handoff: **pass**. The setup at 890 is
   equivalent (above), and its rows fail on 893 and 895.
5. (respec 1) A warning on exit 0 is logged and does not block, for both calls: **pass**. The tests at 858 and 868
   are unchanged apart from the setup. Their rows fail on 863, 864, 865, 866, 873, 874, and 875.
6. Pre-existing tests keep their assertions: **pass**. Across the whole branch, the test-file diff only adds tests,
   and the delta replaces setup lines only.
7. No INVARIANTS.md regressions: **pass**. The delta is test-only.

## Invariants touched

The delta touches no production path. The holds from review 6 still stand: Merging stays gated, Rules agree across
agents, and Plugin paths stay portable.

## Mutation record

- I ran `mutation-items.sh` over the full range (`origin/main`) and got
  `at 9c16c546fde7cc3d3d86fde7fbdf47dd3108c65a a43fa718caeb9a86`. That equals the hash quoted in implementer
  report 7. No acceptance-test report of ENG-201 exists, so the hash comparison applies.
- All 24 printed items (842-895) have a row in report 7, and each row's failing line is the item's own. 856 and
  875 fail inside `assertSet` at 267, called from the item's line. No row is empty.
- Over the delta range (`4057bf9..HEAD`), the script prints no items: the delta adds or changes no assertion or
  test.

## Lint

I ran `commands.lint` through run.sh in the scratch: exit 0, no output.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no UI.

## Non-blocking notes

- `respec_written` writes the ticket file only when ticket kwargs are given, so `respec_written(risk="high")`
  alone would leave the file's Risk unset while the reply says `high`. No current caller does this.
- The notes from review 6 still stand: the 842/858 and 849/868 test pairs overlap, and an error handoff uses the
  first stdout line of the lint.

## Coverage

- Reviewed: the delta in `tests/acceptance/test_run_pass.py`, the `ticket`/`ticket_text` defaults it relies on, and
  the branch-wide test-file diff.
- Production code was not re-reviewed, because the delta does not touch it (delta mode).
- I ran no acceptance tests (the role rule).
- The REPO.md Review checklist Every diff items do not apply to a test-only delta.

## Verdict
verdict: APPROVE
tip: 9c16c546fde7cc3d3d86fde7fbdf47dd3108c65a
