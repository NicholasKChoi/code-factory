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
  - Agent sessions count toward `sessions` (distinct ids across pass, discovery, and `agent:` lines). An id on two or more log lines (`agent:` or pass) is one session: its logged cost is the sum of those lines' `cost=` fields (each also counts in `logged`, as today), and it is attributed to the first `agent:` line's `<agent>` and `<id>`. An `agent:` line without both `<agent>` and `<id>` before `session=` is ignored like any other unmatched line.
  - Update the header to state these rules: the "Log lines read" and "Attribution" paragraphs (including rules 6 and 7, which now say the session transcript is `manager` only for a pass or discovery session, and an `agent:` session's own cost goes to its `<id>` ticket), and the "Stdout" paragraph (`logged` sums every `cost=` field except a `session=driver` pass line's; `manager` runs are pass and discovery sessions with a transcript; an `agent:` session is a run of its `<agent>`; `unattributed` covers `session=None` on `agent:` lines too).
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
- [ ] (respec 1) An id on two `agent:` lines with different costs counts as one session whose logged cost is their sum, charged to the first line's agent and ticket, and `logged` includes both; agent sessions are counted in `sessions`; an `agent:` line with no `<id>` is ignored.
- [ ] (respec 1) No sentence of the `drive-cost.py` header contradicts these rules (Log lines read, Attribution rules 1-7, Stdout); review checks it.
- [ ] The existing `drive-cost.py` tests keep their assertions and pass unchanged.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: the header's Stdout paragraph and Attribution rules 6-7 became untrue and were not in Scope; `sessions` counting and a repeated `agent:` id were open.
- Changed: Scope adds those header edits and the two counting rules; two criteria added.
- No branch work exists yet.

## Re-spec 2 - 2026-11-22

- Underspecified: a repeated session id's logged cost was "taken once" while `logged` sums every line.
- Changed: repeated lines sum, as the script does today, attributed to the first `agent:` line; an `agent:` line with no id is ignored.
- No branch work exists yet.

## Rework 1 - 2026-11-25 (review)

Bounced by review (reports/ENG-156-review-6.md) at `ab5513cefa324aa134a0759dbd10acbc1d659171`. No gate had passed the task before.

Findings:

- `scripts/drive-cost.py:51-54`: the Agent rows sentence counts agent sessions with no transcript and `session=None` discovery lines as runs of their agent; the code counts both as `unattributed` (fails criterion 8, respec 1).
- `tests/acceptance/test_drive_cost.py:238,253,262,278,306-307,310`: assertions and table rows with no recorded break that fails them first (review-6 findings 2-7 name each).

Required fixes:

- [ ] Replace `scripts/drive-cost.py:51-54` with the exact Agent rows sentence in review-6 finding 1, reflowed to the file's line width.
- [ ] For each assertion or row in review-6 findings 2-7, record in the implementer report the break review-6 names and the assertion it fails first, or delete the assertion or row.

## Rework 2 - 2026-11-25 (review)

Gate bounced: review (REQUEST CHANGES, tip 1a10d62a6dfd3041383fdcdec2d2e548a86075b4). Rework 1's fixes landed. Full findings: `reports/ENG-156-review-8.md`.

### Findings

- `tests/acceptance/test_drive_cost.py:231-233`: three stray log lines in `test_agent_lines_are_not_passes_and_stray_agent_text_is_ignored` (`agent:` later in the line; no `HH:MM` prefix; session after ` | `) have no recorded break.
- `CHANGELOG.md:5` (text): "An agent session is charged to its `<agent>` row" is false when the session has no transcript; its cost goes to `unattributed`.

### Required fixes

- [ ] Record a break for each of lines 231, 232, 233 (the review report names them: `AGENT_LINE` with `.*?`, `AGENT_LINE` with an optional prefix, `head = line`), each failing line 237, or delete the line.
- [ ] `CHANGELOG.md:5` (text): replace the sentence with the review report's replacement, keeping the facts it lists.
