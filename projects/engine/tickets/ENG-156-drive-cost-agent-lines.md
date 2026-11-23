# ENG-156: Attribute drive-log `agent:` lines in drive-cost.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M4
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (the script is under `scripts/**`; it calls no `gh` and opens nothing)
- **Unverified assumptions**: none
- **LOC estimate**: 50 (`scripts/drive-cost.py`: `LOG_LINE`, `read_logs`, `build_session`, `render`, header; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: M4 criterion M4.5; design/M4.md Contracts "Log lines" (Drive log, Pass line, Cost attribution)

## Context

Under `passDriver: script` a pass has no manager session: `drive-loop.sh` logs one `HH:MM agent: <agent> <id> session=<sid> cost=<usd> model=<m>` line per agent session before a pass line that carries `session=driver`. Today `drive-cost.py` ignores `agent:` lines and treats `driver` as a session id with no transcript, so a driver pass shows up as missing transcripts and unattributed cost, and the M4 measurement (M4.5) cannot split cost by agent and ticket.

## Scope

- `scripts/drive-cost.py`, header contract and parser (`LOG_LINE`, `read_logs`, `build_session`, `render`):
  - Read `agent:` lines as a third log line kind, taking `<agent>`, `<id>`, `session=` and `cost=` from the part before the first ` | `. `agent:` lines do not count as passes.
  - A session named by an `agent:` line is charged to `<agent>` (not `manager`) and to ticket `<id>` when `<id>` matches `idPrefix`-`\d+`, otherwise to ticket `-`. Its cost is still split across its transcript and any subagent transcripts by the existing weighted-token rule, and its subagents keep their own agent type and tickets. The session counts as one run of `<agent>` in the agent table, not a `manager` run. A session id on an `agent:` line is attributed as an agent session even if the same id also appears on a pass line.
  - A missing or unreadable transcript, `session=None`, and `cost=-` follow the existing rules (unattributed cost, `transcripts missing`), now also for `agent:` lines.
  - A pass line whose `session=` is `driver` adds no session and no cost, and no `manager` cost or run; it still counts as a pass. Its `cost=` field is excluded from `logged` because the `agent:` lines carry that money.
  - Update the header's "Log lines read" and "Attribution" paragraphs to state these rules, including that `logged` sums the `agent:` lines' `cost=` fields.
- `tests/acceptance/test_drive_cost.py`: new cases built with the existing `Project` helpers: a log with a driver pass (`session=driver`) and its `agent:` lines; a mixed log with a session pass and a driver pass.
- `CHANGELOG.md`: add an entry under `## Unreleased`.
- Existing tests and docs: the search found `tests/acceptance/test_drive_cost.py` (its fixture holds no `agent:` or `driver` line, and its `issue:` line with `session=` must stay ignored; existing tests keep their expected values), `tests/acceptance/test_pass_context.py` (pins the `allow.sh` rule only), the retro agent's cost step and the guide's pipeline table (name the tool, describe no log format). None becomes untrue.

**Out of scope:** the driver and `drive-loop.sh` that write the lines (siblings in M4); retro and guide wording; changing the stdout table shape or exit codes.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] In a log with a driver pass line (`session=driver`) and `agent:` lines of different agents, each with a transcript, each session's cost is charged to its own `<agent>` row and its `<id>` ticket row, the `manager` row has no run and no cost from that pass, and `unattributed` is zero.
- [ ] A driver pass line adds no session, no `transcripts missing`, and no `logged` cost, but does count in `passes`; a test fails if `driver` is looked up as a transcript or if the pass line's cost is added on top of the `agent:` lines' cost (double counting).
- [ ] A mixed log (a session pass with a transcript, and a driver pass) reports the session pass's cost under `manager` and its subagents as today, and the driver pass's agents under their own rows; the totals equal the sum of both.
- [ ] An `agent:` line whose `<id>` is not a ticket id of `idPrefix` (for example a batch label) charges ticket `-`; one with `session=None` or `cost=-`, or with no transcript found, follows the existing unattributed and `transcripts missing` rules.
- [ ] An `agent:` session with subagent transcripts keeps the subagents' own types and tickets, and the session itself is not counted as a `manager` run.
- [ ] `agent:` lines are not counted as passes, and a line that merely contains `agent:` later in its text or lacks the `HH:MM ` prefix is ignored.
- [ ] The existing `drive-cost.py` tests keep their assertions and pass unchanged.
- [ ] No INVARIANTS.md regressions

## Open questions

none
