# ENG-252 spec-gate report 12

Read at origin/main. `ticket-lint.py` printed no errors. Its warnings are sibling-overlap on shared hub files and files this ticket only reads (spec-gate 4 and 6 accepted these), and review-only on criteria 14 and 15, which cover prose no test can run.

The gaps from earlier gates stay closed. The open gap is the one tech-lead raised (`batch-ENG-252-ENG-252-tech-lead-3.md`, with the detail in its Spec gaps). The ticket does not handle it: it has no mention of `ARCHIVE.md`.

## Notes

- `merge.sh open` is the only part affected. `qualify` and `stack` are not, because `stack` ignores a dependency with no row, which is correct for an archived integrated dependency.
- `scripts/graph.sh archive <id>` appends the retired row to `ARCHIVE.md` beside `TASK-GRAPH.md`, and `state.graph` reads only `TASK-GRAPH.md`. The real engine `ARCHIVE.md` holds integrated rows with a `pr` (for example ENG-099, ENG-112, ENG-113), and the run logs keep those PRs' decline lines.
- ENG-256 wires `merge.sh open` into Final summary Needs you, so the gap would list every archived merged PR there once it lands.
- Risk `high` stays right. The hotspot "open lists a merged PR" needs the failing-test criterion in the gap below.
- Non-blocking, from tech-lead: `stale-body.sh check` runs with no subprocess timeout in `automerge.py`. The implementer may add one, and the ticket need not dictate it.

## Spec gaps

- Scope `merge.sh open`, and criterion 11 - the "open under the Final summary rule" test counts a task row with that `pr` as `integrated` only from `TASK-GRAPH.md` rows (`state.graph`). A row that `graph.sh archive` moved to `ARCHIVE.md` is not read, so an integrated PR whose decline line is in a run log is listed as open (25 lines on the real engine state). An implementer would guess whether `ARCHIVE.md` counts as a task row, and a wrong guess lists merged PRs as Needs you - fix: Scope states that a row in `ARCHIVE.md` beside `TASK-GRAPH.md` (absent file means no rows) counts as a task row for the `integrated` test, and that `open` reads it with the same table parser and an unreadable `ARCHIVE.md` is exit 2 like the graph. Add a criterion: with `TASK-GRAPH.md` lacking the row, an `ARCHIVE.md` holding an `integrated` row with `pr` 14, and a run log `needs-you: #14 not auto-merged: risk z`, `merge.sh open` exits 0 and prints no `open #14` line; the same log with an archived row that is not `integrated` still lists it; a test fails if `open` reads only `TASK-GRAPH.md`. Update the Final summary rule wording in Scope accordingly.

## Verdict

verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
