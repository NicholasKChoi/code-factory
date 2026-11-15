# ENG-009: Total each pass's cost in the drive log

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (the log format is described in `commands/manage.md` and `docs/guide.md`); Merging stays gated (`scripts/**`; the change adds no `gh` calls and does not touch PR creation or merging)
- **Unverified assumptions**: the `claude -p --output-format stream-json` final `result` record carries `total_cost_usd` as a JSON number for a pass that finished, and the field may be absent or null when a pass dies without a result
- **LOC estimate**: 30 (`scripts/drive-loop.sh`: `summarize()` output plus a running sum and an end line; docs and changelog excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: discovery milestone 2026-11-14, report discovery/milestone-2026-11-14-1.md

## Context

`scripts/drive-loop.sh` `summarize()` prints each pass's `total_cost_usd` as `cost=<n>` in the per-pass
log line in `reports/drive-<time>.md`, but nothing adds the passes up, so an owner reading the log cannot
see what a drive has spent. A later dollar cap needs the same running total; this ticket adds the total
only, not the cap.

## Scope

- `scripts/drive-loop.sh`: keep a running sum of the passes' `total_cost_usd` for the loop's lifetime. A
  pass whose result has no numeric cost (no result record, null, absent) adds nothing and must not break
  the sum or the loop. Passes that are retried after a failure or paused for the usage limit and redone
  all count, since each spent money. `summarize()` is where cost is read today (a python heredoc whose
  output the caller splits with `read -r result line`); expose the numeric cost to the caller without
  breaking that split.
- Each per-pass log line shows the running total after that pass, and the log's final lines (before or
  with `ended`) show the loop's total. Both appear on every exit path that writes `ended`, including the
  pass-cap and failed-pass stops. A loop that restarts itself through the rerun `exec` at the end starts
  a new log and a new total; that is fine.
- Round the total for display so float sums do not print as `0.30000000000000004`. Rule (respec 1): at
  most 4 decimal places, trailing zeros allowed, so costs of 0.1 and 0.2 total to `0.3`, and a single
  sub-cent pass (such as 0.0123) is not shown as 0. The implementer picks the exact format and records
  it in the report.
- A `total_cost_usd` that is a JSON boolean is non-numeric and adds nothing (respec 1; Python's
  `isinstance(x, (int, float))` accepts `true`, so the check must exclude `bool`).
- Docs that describe the log: the usage header comment in `scripts/drive-loop.sh`, `commands/manage.md`
  (Fresh-session loop: "logs each pass's session, cost, and headline"), and `docs/guide.md` (the drive
  paragraph naming `reports/drive-<time>.md`, which today never names cost: add one clause saying the
  log records each pass's cost and the loop total) (respec 1). Fix each statement that stops being
  complete once the total is logged; do not add measured figures. The released `CHANGELOG.md` history
  that describes the old log stays unchanged.
- `CHANGELOG.md` `## Unreleased`: add an entry.
- Loop control is untouched: pass cap, fingerprint, retry, limit-wait, lock handling, and exit codes
  behave exactly as before. The log gains lines; nothing parses it (`bot/run.py` only starts the loop).
  No new cap, env var, or stop condition.

**Out of scope:** the dollar cap (a design decision on its own: limit, scope, what stops), per-agent
cost breakdowns, persisting totals across loops, any change to `bot/`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] After a pass whose stream reports a cost, its log line shows the running total including that pass; with two passes of known costs the second line's total is their sum.
- [ ] The log ends with the loop total, and it equals the sum of every pass's cost, including retried failed passes that reported one.
- [ ] A pass with no result record or a null/absent `total_cost_usd` adds nothing, still logs its line, and the loop's status, retry, and stop behavior are the same as before; a test fails if such a pass crashes the loop or turns the total into a non-number.
- [ ] The total is shown rounded to at most 4 decimal places: passes costing 0.1 and 0.2 print a total of `0.3`, and a pass costing a sub-cent amount is not shown as 0 (a test with each case checks the printed value) (respec 1).
- [ ] A pass whose `total_cost_usd` is a JSON boolean adds nothing to the total (respec 1).
- [ ] Loop control is unchanged: the existing pass-cap, failed-pass, and usage-limit paths keep their log lines (apart from the added total) and exit codes. Tests need not cover the usage-limit wait path (it sleeps); retry with `CODE_FACTORY_DRIVE_RETRY_WAIT=0` covers retried passes (respec 1).
- [ ] An acceptance case under `tests/acceptance/` (new `test_drive_loop.py` on `fixture.py`) runs `drive-loop.sh` with `CLAUDE_BIN` pointing at a stub that emits stream-json for the cases above, and asserts the log. It fails if the sum is dropped or reset between passes. The stub answers `plugin list --json` and emits a system init record with `code-factory:manage` in its slash commands (else the pass is classed noplugin); passes that must count as changed modify `TASK-GRAPH.md`; the test sets `CODE_FACTORY_DRIVE_RETRY_WAIT=0` and a short debounce so it does not sleep (respec 1).
- [ ] The three docs in Scope (usage header, `commands/manage.md`, `docs/guide.md`) each say the log includes the cost total; no doc claims the log records only per-pass cost (respec 1).
- [ ] `commands.lint` and `commands.unit` pass; pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions; the diff adds no `gh` call.

## Open questions

none

## Re-spec 1 - 2026-11-14

- Underspecified: the rounding rule, the guide.md doc requirement, the adjacent Merging-stays-gated invariant, and stub-setup and boolean-cost notes.
- Changed: added the 4-decimal rounding rule with cases, a guide clause, the invariant, the boolean rule, test notes; Chore confirmed and the question removed.
- Stands: all prior scope; no branch work existed.

## Rework 1 - 2026-11-14 (review)

Bounced by review at tip 51aa6afcd16170640d4f28c95392797be7ea60b3 (report reports/ENG-009-review-1.md). No earlier gate had passed it.

Findings:
- `tests/acceptance/test_drive_loop.py:79-111`: four test blocks (running total, sub-cent, non-numeric, retried) run the same steps and differ only in inputs and expected totals; the two stop tests share a shape plus an exit-code and stop-line check. common.md Tests requires a table walked with `subTest`.

Required fixes:
- [ ] Fold them into one `CASES` table walked with `subTest`: columns name, steps, env, exit code, optional stop line, per-pass totals, final total. Every current row and expected value stays as it is.
- [ ] Each row builds its own `Scratch()` registered with `addCleanup` and passes it into `drive()` (the log file name changes once a minute and the stub's call counter would carry over if rows shared one).
- [ ] Re-run `python3 -m unittest discover -s tests/acceptance` and record the result.
