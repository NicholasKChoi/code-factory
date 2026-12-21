# ENG-254: Add scripts/rework.py append, the Rework section writer for the manager and the driver

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M6
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (`scripts/**`; `scripts/rework.py` only writes a ticket file and sets a row to `rework`, it opens, un-drafts, and merges nothing); Rules agree across agents (`commands/manage.md` Rework in place changes; one statement of the section-writing rule remains, in `scripts/rework.py`'s header, and the prompt points to it); Plugin paths stay portable (the new prompt call uses `${CLAUDE_PLUGIN_ROOT}`)
- **Unverified assumptions**: none (the script runs `ticket-lint.py` and `graph.sh set` as subprocesses in tests on a scratch state dir)
- **LOC estimate**: 240 (new `scripts/rework.py` ~200 moved from `scripts/run-pass.py` `rework_sections`, `latest_rework`, `criteria_items`, `apply_criteria`, and the write half of `Pass.bounce`, plus a ~50 line CLI, error types, and the flag and verdict-word checks, minus the code deleted from `run-pass.py`; business logic only, tests excluded)
- **Depends on**: ENG-246
- **On merge**: none
- **Source**: design M6 Modules and Contracts (rework.py, as amended by DQ7), plan M6 outline G; M6.6, M6.5

## Context

Writing a Rework section (count, heading, `Source:` line, copied Required fixes, `criterion:` rewrites, lint, status, `reworkCount`) is done twice today: by the manager from `commands/manage.md` Rework in place steps 1 and 2, and by `scripts/run-pass.py` `Pass.bounce`. The manager's prose (about 4.2 KB) is the load-budget cost, and the two copies can drift. This ticket moves the mechanical half into one script both call, with the same output the driver writes today.

## Scope

New `scripts/rework.py`, header states the contract in the shape of `scripts/declines.py`; stdlib only; reads the graph through `state.graph` (ENG-246) and imports `verdict.py` by path with `importlib` (as `run-pass.py` `_load_verdict` does). It is both a CLI and importable: the CLI is a thin wrapper over an importable `append` function that raises typed errors the CLI maps to exit codes.

CLI per design M6, without its `--rebase` (see Flags below): `rework.py append <PROJECT_DIR> <id> <report> <gate> [--text]`. `<gate>` is `review`, `acceptance-test`, or `suite`, and it is also the `verdict.parse` agent for `<report>`. Behavior is `Pass.bounce`'s write half, moved unchanged:

- N is the count of `## Rework` headings outside fences plus 1 (never `reworkCount`). Heading `## Rework N - <today> (<gate>)`, with `, text` appended for `--text`.
- Second line `Source: reports/<basename of report>; passed tips: <gate>=<sha>, ...|none; bounced tip: <sha>`, blank line, `### Required fixes`, then the report's Required-fixes items verbatim, appended after the ticket body with one blank line between. For a `suite` report the items are those of the `### <id>` group; no group heading is copied.
- Passed tips: carried from the latest Rework's `Source:` line (void after a later `## Re-spec` heading, as `latest_rework` does today), the bounced gate's own entry dropped, and for `acceptance-test` the row's `branchTip` recorded as `review`; for `suite` always `none`. Listed in gate order (review, acceptance-test, suite).
- Bounced tip: the verdict's `tip:` key, or for `suite` the `sha:` key, else the row's `branchTip`.
- Each `criterion: <n>:` rewrites Acceptance criteria item n in place and each `criterion: new:` inserts before the `No INVARIANTS.md regressions` item (else after the last item), all tagged `(rework N)`.
- After the write: `ticket-lint.py --graph <TASK-GRAPH.md>` on the ticket, then one row set to `status=rework`, plus `reworkCount=<n+1>` unless `--text`. `reworkCount` comes from the row (a non-numeric cell counts as 0).
- (respec 1) Report checks, all before any write: a report `verdict.parse` raises `Unparsed` on (including a missing file) exits 2 with verdict.py's reason on stderr. A verdict word other than the gate's bounce word (`REQUEST_CHANGES` for review, `IMPL_DEFECT` for acceptance-test, `FAIL` for suite) exits 3 with the word on stderr, whatever the report holds; so does a bounce word with no Required-fixes item for the task (for suite, no `### <id>` group).
- (respec 1) Flags: `--text` is valid only with gate `review`, and only when the report's `text-only` key agrees with it: `--text` on a report without `text-only: yes`, or no `--text` on a report with `text-only: yes`, exits 2 with the reason on stderr and writes nothing. This matches the Text-only kind, which for review is `text-only: yes`, and the driver's rule today (`Pass.bounce` takes text-only from that key). There is no `--rebase` flag, departing from design M6's `[--rebase]`: a `(rebase)` Rework comes from an aborted rebase-agent run (Rebases) or an owner decision, none of which yields a report with `## Required fixes` and a verdict block, so no caller could pass one; the Rebase kind stays hand-written with the other gates without a report (design M6 Error table, "a gate without a report").
- Prints `rework <id> <N> <reworkCount>` (the count after the call) on stdout, and each `: warning: ` line of a passing lint on stderr. Exit 0; 2 for usage (including the flag rules above), a missing ticket file, an id with no row, an unparsed report, or a `criterion: <n>:` past the list (nothing written, reason on stderr); 3 for a non-bounce word or no Required fixes (nothing written); 4 for lint errors (section written, row unchanged, lint output on stderr). It decides neither the `reworkCap` nor the re-spec threshold.
- (respec 1) The importable seam, which the CLI and the driver both use. `append` takes the project dir, id, report path, gate, and the text flag, plus two optional callables: the ticket write (path, text) and the row set (the cells to set). The defaults write the file and make one `graph.sh <graph> set <id> <cells>` call; the driver passes its own `Pass.write_ticket` and `Pass.set_row(rid, gate=gate, ...)`, so the row is set by exactly one `graph.sh set` call per bounce and the driver's run-log line, move, `changed`, and touched-file bookkeeping stay where they are. On success it returns N, the new `reworkCount`, and the lint warning lines. Its errors carry what the driver's handoff reasons need: the criterion number for a past-the-list rewrite, N and the lint output for a lint failure, and the reason text for the rest. The exact names of the function, result, and error types are the implementer's, stated in the header.

`scripts/run-pass.py`: delete `rework_sections`, `latest_rework`, `criteria_items`, `apply_criteria` and the `REWORK_HEAD`, `SOURCE`, `CRIT_ITEM` patterns they alone use, and import them from the new script (rework.py) by path (the remaining readers of `latest_rework`, for model choice, the delta inputs, and `Pass.plan`, keep working). `Pass.bounce` keeps the `reworkCap` and `respecThreshold` checks (they read `rework_sections`) and its handoffs, then calls `append` through the seam above for the rest, passing `text` from the report's `text-only` key as it derives it today. Every observable result stays the same: ticket text, row cells, run log lines (`set <id> rework reworkCount=<n>` once per bounce, lint warning lines), the in-memory move and touched-file bookkeeping, the handoff reasons for no Required fixes, a criterion past the list, and a lint failure (`ticket-lint after Rework <n>: <first lint line>`), and their order: a report with no Required fixes hands off as "no Required fixes" even when the cap is also reached, as today. `tests/acceptance/test_run_pass.py` keeps its assertions; none is expected to change. Examples of existing cases that pin these results: `test_request_changes_writes_rework`, `test_lint_failure_after_rework`, `test_warning_after_rework_is_logged`.

`commands/manage.md` Rework in place: step 1's copy, `criterion:` rewrite and count rules, and step 2's status and `reworkCount` bookkeeping for a review, acceptance-test, or suite bounce become one call, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rework.py" append "$PROJECT_DIR" <id> <report> <gate>` (`--text` for a text-only review bounce, per the Text-only kind), alone in its own Bash call, with the exit table (0, 2, 3, 4) the manager acts on and a pointer to the script header for everything else. The statements that become untrue or duplicate the script: the "Append `## Rework N - <date> (<gate>)`" mechanics, N is the count rule, the copy-verbatim and `criterion:` paragraph, the bump of `reworkCount`, and the "A Rework section the pass driver (`run-pass.py`) wrote has a `Source:` line" paragraph (it becomes a pointer; the delta-base meaning of `Source:` stays stated once where the manager acts on it). The hand-written path for tech-lead via an owner answer, babysit, owner, and rebase gates (Findings with `file:line`, own Required-fixes list, the manager's lint and `graph.sh set`), the Text-only and Rebase kinds' meaning, step 3, and the "cut a new ticket" rule stay. The two other places that tell the manager to append a `(rebase)` Rework or an escalated Rework by hand (Rebases, Auto-merge ESCALATE) keep pointing at the hand-written path. Do not change other `manage.md` sections. Sibling tickets (ENG-247 through ENG-257) edit other `manage.md` sections and other `run-pass.py` functions; this ticket's regions (Rework in place, and the moved helpers plus `Pass.bounce`) are disjoint from theirs, so it runs in parallel with them and conflicts are left to the rebase agent.

Docs and comments made untrue, as a rule plus the sites found: `scripts/run-pass.py` header paragraph "Driver-written Rework" (it states the section format; becomes a pointer to the new script (rework.py)'s header). `docs/guide.md` says the driver writes the Rework section "itself" on a bounce; that stays true (the driver still writes it, through the script), so it is left alone. A search of `docs/`, `README.md`, `agents/`, `pipelines/`, `references/`, `scripts/`, and the tests for the section format (`passed tips`, `## Rework N`, `criterion: new`) found no other statement this change makes untrue: `references/common.md`, `agents/review.md`, and `scripts/verdict.py` describe the report's `criterion:` lines, and `scripts/graph.sh` and `scripts/ticket-lint.py` the heading's existence and shape, all unchanged.

Tests: new `tests/acceptance/test_rework.py` on `ScratchCase` (exemplar `tests/acceptance/test_lock.py`) running the script as a subprocess on a scratch project dir with a ticket, graph, and a verdict-block report. `tests/acceptance/test_run_pass.py` and `test_load_budget.py` / `test_allow_coverage.py` keep passing (the allow rule for `scripts/rework.py` arrives with ENG-246). No migration and no `stateVersion` bump: no state file format changes.

**Out of scope:** `model.py`, `gate-skip.py`, `runlog.py`, `reconcile.py`; lowering `MANAGE_LIMIT`; the Re-spec route and Rebases prose; moving the cap or re-spec threshold decision into the script; any gate without a report (owner, babysit, tech-lead via an answer, rebase), which stays hand-written.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Appending to a ticket with K existing `## Rework` sections writes heading N = K + 1 regardless of the row's `reworkCount`, with today's date and the gate; a heading-like line inside a code fence is not counted. A test fails if N is taken from `reworkCount`.
- [ ] The Source line and checklist: a `review` bounce writes `passed tips: none` on a ticket with no earlier Rework, with the bounced tip taken from the report's `tip:` and, when the report has none, from the row's `branchTip`; an `acceptance-test` bounce records the row's `branchTip` as `review`; a later bounce carries earlier passed tips forward but drops its own gate's; passed tips are void after a later `## Re-spec` heading; the report's Required-fixes items are copied verbatim under `### Required fixes`.
- [ ] A `suite` report copies only the items of the `### <id>` group (not another task's group, not the heading), records `passed tips: none`, and takes the bounced tip from `sha:`. A test fails if another task's items are copied or earlier passed tips are carried.
- [ ] `criterion: <n>:` replaces item n in place and `criterion: new:` inserts before the `No INVARIANTS.md regressions` item (after the last item when that anchor is absent), each tagged `(rework N)` with the heading's N; a `criterion: <n>:` past the list exits 2 with the reason on stderr and leaves the ticket and the graph byte-identical. A test fails if a past-the-list rewrite is partly applied.
- [ ] (respec 1) Without `--text` the row ends `status=rework` with `reworkCount` raised by one, printing `rework <id> <N> <reworkCount>`; `--text` on a review report with `text-only: yes` writes a `(review, text)` heading and sets `rework` with `reworkCount` unchanged. The written ticket passes `ticket-lint.py` for both heading forms. A test fails if `--text` bumps `reworkCount`.
- [ ] (respec 1) The flag must agree with the report: `--text` with gate `acceptance-test` or `suite`, `--text` on a review report with `text-only: no`, and no `--text` on a review report with `text-only: yes` each exit 2 with the reason on stderr and leave the ticket and the graph byte-identical. A `--rebase` argument is a usage error (exit 2). A test fails if any of these writes a section.
- [ ] (respec 1) A report verdict.py cannot parse (a missing `## Verdict` block, a missing file) exits 2 with verdict.py's reason on stderr; a parsed report whose word is not the gate's bounce word (`APPROVE` for review, `PASS` for acceptance-test or suite) exits 3 even when it holds Required-fixes items; a bounce report with no Required fixes for the task exits 3. Each leaves the ticket and the graph byte-identical. A test fails if an unparsed report exits 3 or a non-bounce word writes a section.
- [ ] A missing ticket file or an id with no row exits 2; a ticket the lint rejects after the write exits 4 with the lint output on stderr, leaves the section in the file, and leaves the row unchanged.
- [ ] (respec 1) Driver behavior is unchanged: `run-pass.py` still hands off (without writing) at `reworkCap`, at `respecThreshold`, and for a missing Required fixes, a criterion past the list, and a lint failure, with the same handoff reasons, and a bounce it writes leaves the same ticket text, row cells, and run log lines as before the move. The existing `test_run_pass.py` cases pass with no edited assertion. A new `test_run_pass.py` case asserts that one driver bounce leaves exactly one `set <id> rework` run-log line and one `graph.sh set` of the row (both hold at the base; the test fails if the script and the driver both set the row), and that a report with no Required fixes on a row at `reworkCap` hands off as "no Required fixes".
- [ ] A `commands/manage.md` Rework in place no longer restates the section format, N count, or `criterion:` rewrite rules for review, acceptance-test, and suite bounces; it calls `rework.py append` and states its exit-code handling, keeps the hand-written path for gates without a report, and `test_allow_coverage.py` and `test_load_budget.py` pass. Review reads the prose against `scripts/rework.py`'s header.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-20

- Underspecified: the exit code for an unparsed report or a non-bounce verdict word, the seam between `append` and the driver (who sets the row, how the driver gets N, lint warnings, and lint errors for its log and handoff reasons), and the `--rebase` and `--text` flag rules.
- Changed: unparsed is exit 2 and a non-bounce word exit 3; `append` takes optional write and row-set callables and returns N, the new `reworkCount`, and lint warnings, with errors carrying the handoff inputs; `--rebase` is dropped (no caller has a report) and `--text` must agree with the review report's `text-only` key; new criteria for the flag, unparsed, and single-set cases.
- No branch work exists yet.

## Rework 1 - 2026-12-20 (review)

Source: reports/ENG-254-review-6.md; bounced tip: 78bb6cee54f1807b104aac5a408cdb98516ee16c

### Required fixes

- [ ] tests/acceptance/test_rework.py:267 - Assert verdict.py's own reasons: needle `"no ## Verdict heading"` for the "no verdict block" row and `"cannot read report"` for the "missing file" row. Breaking `scripts/rework.py:237` to `raise UsageError(f"{report}: unparsed")` must fail both rows: before the break stderr holds the reason, after it holds only `<path>: unparsed`. Record the break in Mutation checks.
- [ ] scripts/rework.py:13 - (text) Replace header lines 13-16 with exactly:
  "Checks, in this order, all before anything is written: the gate is review, acceptance-test, or
  suite, and --text comes only with review; the row exists and its ticket file reads; the report
  parses; its word is the gate's bounce word; for review, --text agrees with the report's `text-only`
  key; it has a Required fixes item for the task (for suite, under `### <id>`); each `criterion: <n>:`
  is within the Acceptance criteria list."
