# ENG-201 review (6)

Branch `eng-201-run-pass-lint-graph`, tip `4057bf95b51e692712fc1e08881aa7fe74e2fac0`, base `origin/main`
(`bb6281739368fe183e7554e2343fb0f3b9814680`, which already holds ENG-194). Full review. Diff:
`scripts/run-pass.py` (+14/-5), `tests/acceptance/test_run_pass.py` (+73).

## Blocking findings

- tests/acceptance/test_run_pass.py:835 - convention - four added tests (`test_lint_after_ticket_gets_graph` 835-839,
  `test_warning_after_ticket_is_logged` 853-858, `test_ticket_risk_change_wins_over_lint_error` 874-878,
  `test_ticket_lint_error_with_matching_risk_hands_off` 890-894) repeat the same setup:
  `self.row(status="draft")`, `self.reply("spec-gate", needs_spec("x [mechanical]"))`,
  `self.reply("ticket", WRITTEN.format(risk=...))`. Three or more added blocks with the same setup must share a
  helper (common.md, Tests); this is on the always-blocking list. Direction: add one helper to `FakePluginCase`
  beside `graph_lint`, e.g. `def respec_written(self, risk="standard", **ticket)`. It runs `self.row(status="draft")`,
  then `self.ticket(**ticket)` when `ticket` is given (so `ttype="Bogus"` / `risk="high"` overrides the file the way
  874 and 890 do now), then the two `reply` calls. Call it from the four tests. Do not change their assertions. The
  test lines move, so re-run `mutation-items.sh` and refresh the Mutation checks table and its `at` hash for the
  items whose lines changed.

## Acceptance criteria

1. Lint after ticket `WRITTEN` passes `--graph` with TASK-GRAPH.md: **pass**. `lint_ticket` (run-pass.py:907-914)
   passes `--graph self.graph_path`, and `on_ticket` calls it (run-pass.py:924). The test at test_run_pass.py:835
   uses a fake lint that exits 1 unless `--graph` is followed by the project's TASK-GRAPH.md (realpath compare,
   827-833). The implementer's record shows it failing at base `bb62817` on line 841 (returncode).
2. Lint after Rework passes `--graph`: **pass**. run-pass.py:1148 now calls `lint_ticket`. The test at 844 failed at
   base on line 850 (handoff not empty), per the record.
3. Risk mismatch: risk-change handoff, no lint error handoff, with the real lint and a ticket that has a Risk
   disagreement plus an unrelated error: **pass**. The risk check now comes before the lint (run-pass.py:921-923).
   The test at 874 uses the real `ticket-lint.py` (run_driver default `SCRIPT`). It first asserts the lint reports
   both the risk error and the `Type is 'Bogus'` error (882-883), then checks for exactly one `return ... risk
   standard -> high` handoff. The record shows it failing at base on 888, and the lint-first swap mutation also
   fails on 888.
4. Matching risk with a lint error: `ticket-lint` error handoff: **pass**. The test at 890 asserts exit 10 and an
   `error ticket ... ticket-lint:` handoff. It passes at base by design: it guards the reorder, and the
   `if False:` mutation fails it on 896.
5. A warning on exit 0 is logged and does not block, for both calls: **pass**. `lint_ticket` logs each stdout line
   containing `: warning: ` only when the exit is 0 (run-pass.py:910-913). The tests at 853 and 865 assert the
   stamped line in stderr (`(?m) t\.md:9: warning: ...$`, the space after `HH:MM`). They also assert that a
   non-warning line is not logged (862) and that the pass goes on as usual (863; 871-872). Each has a mutation
   record failing on its own line. The message form matches the real lint's `print` (ticket-lint.py:79).
6. Pre-existing tests keep their assertions: **pass**. The diff only adds to test_run_pass.py; no existing line
   changed.
7. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. No gh call was added. A lint error still stops the ticket with an
  error handoff, and a warning never changes the return code.
- Rules agree across agents: **holds**. The driver's two calls now match `commands/manage.md:919` and `:987`
  (`--graph "$PROJECT_DIR/TASK-GRAPH.md"`). manage.md states no order for the risk check versus the lint, so the
  reorder contradicts nothing.
- Plugin paths stay portable: **holds**. Only `self.script("ticket-lint.py")` is used.

## Contract and checklist

- spec-checklist: Key surfaces unchanged (the handoff line format is unchanged; the same `ticket-lint:` and
  `ticket-lint after Rework N:` prefixes are kept). Nothing out of scope is implemented: the spec-check call, the
  `ticket-lint.py` code, and the handoff text are untouched. No open question was answered with an invented
  constant. The name `lint_ticket` states intent. The engine items whose Paths match `scripts/**` hold: no new
  gh pr create, ready, or merge.
- Bug type: the fix is at the cause the ticket names (the two call sites in run-pass.py). The regression record is
  taken at base `bb62817` (= the merge-base), and each of the bug's tests fails on the assertion that names the bug.
- Mutation record: I ran `mutation-items.sh` over `origin/main` and got
  `at 4057bf95b51e692712fc1e08881aa7fe74e2fac0 695e503f3310c380`, equal to the hash in implementer report 5. No
  acceptance-test report exists. Every one of the 24 printed items has a row whose failing line is its own
  (851/872 fail inside `assertSet` at 267, called from the item's line). No empty rows.
- Docs: the module docstring's Rework paragraph ("then ticket-lint.py", run-pass.py:98) is still true. The docstring
  states no order for the ticket-agent follow-up. `docs/guide.md` LOOP only names the script. The implementer
  added no comments or docs, and none are needed.
- REPO.md checklist, Every diff: no REPO.md field, state format, or prompt changed, so no migration or reader update
  is due. Scripts: the usage header still matches the argument parsing. There is no destructive step and no new git
  command.

## Lint

I ran `commands.lint` in the scratch: exit 0, no output (shellcheck was present; nothing was printed).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section is skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no UI.

## Non-blocking notes

- `test_lint_after_ticket_gets_graph` (835) is subsumed by `test_warning_after_ticket_is_logged` (853). Both use
  the same fake and setup, and 853's assertions are a superset. `test_lint_after_rework_gets_graph` (844) and 865
  overlap the same way, except for 844's `## Rework 1` check. Folding each pair is optional; the helper above is
  the required part.
- This predates the diff and is out of scope ("printing warnings in handoffs"): on a lint error, the handoff uses the
  first stdout line (run-pass.py:926, 1150). That line can be a warning printed before the error, for example a
  `docs` or `loc` warning. `sibling-overlap` prints last (ticket-lint.py:511-512), so this diff adds no new case.

## Coverage

Reviewed: `scripts/run-pass.py` (the diff, plus `sh`, `log`, `script`, the spec-check lint call at 857, and the
Rework writer 1100-1155), `tests/acceptance/test_run_pass.py` (the diff, the base helpers 180-325, `FakePluginCase`,
and the sibling re-spec tests 465-530), `scripts/ticket-lint.py` (output form and check order), and
`commands/manage.md` lint calls. I ran no acceptance tests (the role rule), and nothing could not be reviewed. The
REPO.md Review checklist sections that apply (Every diff, Scripts) exist and were followed.

## Required fixes

- [ ] tests/acceptance/test_run_pass.py:835 - Add a `FakePluginCase` helper (e.g. `respec_written(self, risk="standard", **ticket)`: `self.row(status="draft")`, then `self.ticket(**ticket)` when given, then `self.reply("spec-gate", needs_spec("x [mechanical]"))` and `self.reply("ticket", WRITTEN.format(risk=risk))`). Use it in the four tests at 835, 853, 874, and 890 in place of their repeated setup, and keep every assertion. Then re-run `mutation-items.sh` and refresh the Mutation checks rows and `at` hash for the moved items.

## Verdict
verdict: REQUEST_CHANGES
tip: 4057bf95b51e692712fc1e08881aa7fe74e2fac0
text-only: no
