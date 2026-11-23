# ENG-155 spec-gate 2

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-155-manage-driver-handoff-and-guide.md
Base: origin/main. Siblings read: ENG-150, 152, 153, 154 ticket files. ticket-lint (with --graph and --spec): exit 0, no errors or warnings.

## Verdict: NEEDS_SPEC

## Gaps

1. **Contracts (item 5, 13) - `list` rejects handoff lines the driver writes, so the file would exit 3 forever.**
   Scope 1 makes an entry valid only when its second field is one of spec-gate, ticket, implementer, docs, review, acceptance-test, suite, tech-lead. The sibling tickets write lines outside that set:
   - ENG-153 Scope 1: `<id> - - - tested <why>` (agent `-`, report `-`).
   - ENG-153 Scope 4: `<id> babysitter - - ci <exit>` (agent `babysitter`).
   - ENG-153 Scope 5: `<id> - - - auto-merge #<n>` (agent `-`).
   - ENG-152 Scope 13: the file form is `<id> <agent> <report path or -> <verdict word or -> <why>`, so `-` is a legal report path and verdict.

   Each of these prints as `malformed:` and makes exit 3. The driver then keeps exiting 10 on every pass until the owner edits the file by hand. These are the driver's own Batch gate, babysit and Auto-merge handoffs, so the default case breaks.

   The routing is also undefined for them. "As if `<agent>` had just returned that report" has no meaning when the agent and report are `-`. Nothing says what the manager does for a `tested` batch hand-off, a `babysitter` launch, or an Auto-merge candidate.

   The `done` key `<id> <report path>` is ambiguous when the path is `-`. An id with two `-` entries (a `tested` line and an `auto-merge` line) would be retired together. A tech-lead report is written once per batch row with the same path, so routing "each entry" would route one tech-lead return N times.

   Fix:
   - State the valid-entry rule from the writers' contract (ENG-152 Scope 13 and ENG-153), including the non-agent kinds (`-`, `babysitter`, `auto-merge`).
   - Name the manager's routing for each kind: Batch gate for `tested`, Mode babysit for `babysitter`, Auto-merge for `auto-merge`.
   - Define the `done` key so it is unique per entry (id, agent and report path, or the whole line).
   - Say that a batch report is routed once, not per row.

   Mismatch with a Depends-on tree, not mechanical.

2. **Untested hotspots (item 16, high risk) - three review-focus items have no test that fails when the logic breaks.**
   - (a) Order of operations: `done` is called after the state change and before any launch the routing starts. A pass that stops partway would route an entry twice, or lose one. The criterion only says manage.md "states" it, which a reviewer reads. No test can fail.
   - (b) Resume point. "Steps the driver already recorded are not redone: row status, `openPRs`, Rework sections, `<why>` say where routing resumes" is judgment in prose. A wrong guess double-sets a row, bumps `reworkCount` twice, or writes a second Rework. Nothing tests it.
   - (c) End-state rule. A reworked ticket's end state is Scope and Acceptance with `criterion:` lines applied (later section wins, an uncorrected one adds a criterion). It lives only in prompts across 5 readers. If any reader ignores `criterion:` lines, the implementer builds the stale criteria or review passes them. The criterion "no statement says ... alone" is a doc search, not a test.

   Fix, per tech-lead's rule to move the decision into tested code the prose calls:
   - Add a `driver-handoff.py` subcommand `end-state <ticket>` that prints the effective acceptance criteria. Each section's `criterion:` lines replace the criterion they correct. Test it with a later-wins case and an adds-a-criterion case. Agents call it, or the rule points at it.
   - Add a subcommand (for example `resume <PROJECT_DIR> <entry>`) that decides the resume point from row status, `openPRs`, Rework headings and `why`, with a table test.
   - Order (a) stays prose. Test it indirectly: `list` plus `done` give an idempotent, re-runnable retire, with a case showing a second pass over the file after a partial `done` routes the remaining entries once.

   Do not offer a waiver. tech-lead returns NEEDS_SPEC for an untested hotspot.

## Notes (non-blocking)

- The `done` failure-path test (criterion 3) cannot use a read-only `reports/` dir when the suite runs as root. Name the injection, for example a monkeypatched or stub `os.replace`, or a directory in place of the target.
- `agents/ticket.md` lines 21, 102 and 190 read a dependency's end state "from its Scope". A driver-reworked dependency's `criterion:` lines are not in Scope (design default b). Decide whether those sites point at the end-state rule. The ticket's search did list `end state` as a search term but names only Re-spec mode.
- manage.md quotes check out against origin/main:
  - Files "Never check between ... an agent's return and its routing" (line 246 area).
  - Re-spec route "two reworks cite the same criterion" (line 836).
  - Fresh-session loop (line 1197).
  - Mode `status` (line 1739).
  - docs/guide.md lines 72, 141, 421 and 442 match the quoted text.
- Item 17: the "manager does not edit a driver-written Rework" exception. Statements of the Rework form are in `commands/manage.md` Rework in place, `agents/implementer.md`, `agents/docs.md` and `templates/ticket.md`, and the ticket covers or justifies each. `docs/guide.md` lines 221 and 230 describe rework in general terms and need no edit.
- Items 1, 3, 4, 6 to 9, 10, 11, 12, 14 and 15: no gap found.
