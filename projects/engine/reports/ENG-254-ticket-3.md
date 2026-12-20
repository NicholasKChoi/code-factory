# ENG-254 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-254-rework-py-append.md

## Summary

"Add scripts/rework.py append, the Rework section writer for the manager and the driver". Component `scripts`, Milestone M6, Risk `standard`, about 240 business-logic lines, Depends on ENG-246. Code read at `origin/main` 2489f11. This re-spec folds in the three spec gaps from `reports/ENG-254-spec-gate-2.md`:

1. **Unparsed and non-bounce reports.** A report that `verdict.parse` raises `Unparsed` on, including a missing file, now exits 2 with verdict.py's reason on stderr. A verdict word other than the gate's bounce word (`REQUEST_CHANGES`, `IMPL_DEFECT`, `FAIL`) exits 3, even when the report has Required fixes. So does a bounce report that has no fixes for the task. Nothing is written in any of these cases. There is a new criterion for each.
2. **The seam between the script and the driver.** `append` takes two optional callables, one for the ticket write and one for the row set. The defaults write the file and make one `graph.sh set` call. The driver passes `Pass.write_ticket` and `Pass.set_row(rid, gate=gate, ...)`, so the row is set exactly once per bounce. The driver's run-log line, move, `changed`, and touched-file bookkeeping stay in the driver. `append` returns N, the new `reworkCount`, and the lint warning lines. Its errors carry the criterion number for the past-the-list case, and N plus the lint output for the lint case. Handoff order is pinned: with no Required fixes the driver still hands off as "no Required fixes" even when the cap is also reached. A new `test_run_pass.py` case covers the single row set and that handoff order. Both hold at the base on purpose, since this is a move that must preserve them.
3. **Flags.**
   - `--rebase` is dropped. A `(rebase)` Rework comes from an aborted rebase-agent run or an owner decision. Neither produces a report with Required fixes and a verdict block, so no caller could use the flag. The Rebase kind stays hand-written.
   - `--text` is valid only with gate `review`, and must agree with the report's `text-only` key in both directions. If it does not, the script exits 2 and writes nothing. This matches how `Pass.bounce` decides text-only today.

The ticket also now has a line saying why it can run in parallel with its sibling tickets.

The criteria cover:
- the N count
- the Source line and passed tips
- the suite group
- `criterion:` rewrites
- the success and `--text` bookkeeping
- the flag and report agreement rule
- unparsed and non-bounce reports
- missing ticket or id, and lint exit 4
- driver behavior unchanged, plus the single-set test
- the manage.md prose

## Diagrams

None. The ticket says no diagram is required (one component, outside the core control loop).

## Open questions

None.

## Overlap and design deviation

- **Design deviation:** dropping `--rebase` departs from the CLI line in design M6 (`[--text] [--rebase]`). The design's own Error table and its "gate without a report" rule back the drop. No sibling ticket uses `--rebase`. The designer may want to drop the flag from design M6 to match.
- **ticket-lint `sibling-overlap` warnings:** these stand. ENG-247 to ENG-257 share files with this ticket (`commands/manage.md`, `scripts/run-pass.py`, `docs/guide.md`, and the allow and load-budget tests), but they edit other sections. This ticket edits only manage.md Rework in place, plus the moved helpers and `Pass.bounce` in run-pass.py. Some of the named files are only reference points, not edits: `scripts/declines.py` (the header shape), `tests/acceptance/test_lock.py` (the exemplar), and `references/common.md`, `README.md`, and `scripts/graph.sh` (they appear only in the list of docs searched). The ticket's `docs/guide.md` sentence is left unchanged. `docs/guide.md` is also a `hubFiles` entry.
- **ticket-lint `review-only` warning (line 61):** this stands. That criterion covers the manage.md prose, which no test can run, and the load-budget and allow-coverage tests back it.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>`: no errors. The only warnings are the ones above. The self-check (items 1-15, 17) is not run because the ticket is `standard`; spec-gate runs it.

## Searches (items 2, 11, 17)

- **What I searched:** `passed tips`, `## Rework N`, and `criterion: new` across `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `scripts/`, and the tests at origin/main.
- **What the change makes untrue:** only the manage.md Rework in place paragraphs and the run-pass.py "Driver-written Rework" header paragraph. Both are already in Scope.
- **What stays true:** `docs/guide.md` ("itself" refers to the driver), plus `references/common.md`, `agents/review.md`, `scripts/verdict.py`, `scripts/graph.sh`, and `scripts/ticket-lint.py`.
- **Tests that pin bounce results:** these are listed in Scope as examples and must keep their assertions. Examples are `test_request_changes_writes_rework`, `test_lint_failure_after_rework`, and `test_warning_after_rework_is_logged`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-254-rework-py-append.md
risk: standard
questions: 0
