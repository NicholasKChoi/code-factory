# ENG-254: Add scripts/rework.py append, the Rework section writer for the manager and the driver

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M6
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (`scripts/**`; `scripts/rework.py` only writes a ticket file and sets a row to `rework`, it opens, un-drafts, and merges nothing); Rules agree across agents (`commands/manage.md` Rework in place changes; one statement of the section-writing rule remains, in `scripts/rework.py`'s header, and the prompt points to it); Plugin paths stay portable (the new prompt call uses `${CLAUDE_PLUGIN_ROOT}`)
- **Unverified assumptions**: none (the script runs `ticket-lint.py` and `graph.sh set` as subprocesses in tests on a scratch state dir)
- **LOC estimate**: 220 (new `scripts/rework.py` ~200 moved from `scripts/run-pass.py` `rework_sections`, `latest_rework`, `criteria_items`, `apply_criteria`, and the write half of `Pass.bounce`, plus a ~40 line CLI, minus the code deleted from `run-pass.py`; business logic only, tests excluded)
- **Depends on**: ENG-246
- **On merge**: none
- **Source**: design M6 Modules and Contracts (rework.py, as amended by DQ7), plan M6 outline G; M6.6, M6.5

## Context

Writing a Rework section (count, heading, `Source:` line, copied Required fixes, `criterion:` rewrites, lint, status, `reworkCount`) is done twice today: by the manager from `commands/manage.md` Rework in place steps 1 and 2, and by `scripts/run-pass.py` `Pass.bounce`. The manager's prose (about 4.2 KB) is the load-budget cost, and the two copies can drift. This ticket moves the mechanical half into one script both call, with the same output the driver writes today.

## Scope

New `scripts/rework.py`, header states the contract in the shape of `scripts/declines.py`; stdlib only; reads the graph through `state.graph` (ENG-246) and imports `verdict.py` by path with `importlib` (as `run-pass.py` `_load_verdict` does). It is both a CLI and importable (the CLI is a thin wrapper over an importable `append` function that raises typed errors the CLI maps to exit codes).

CLI per design M6: `rework.py append <PROJECT_DIR> <id> <report> <gate> [--text] [--rebase]`. `<gate>` is `review`, `acceptance-test`, or `suite`; it also picks the `verdict.parse` agent for `<report>`. Behavior is `Pass.bounce`'s write half, moved unchanged:

- N is the count of `## Rework` headings outside fences plus 1 (never `reworkCount`). Heading `## Rework N - <today> (<gate>)`, with `, text` appended for `--text`; `--rebase` writes the gate as `rebase` (`(rebase)`, the only form `ticket-lint.py` accepts and `commands/manage.md` Rework in place names), because the design's `(<gate>, rebase)` shape fails lint.
- Second line `Source: reports/<basename of report>; passed tips: <gate>=<sha>, ...|none; bounced tip: <sha>`, blank line, `### Required fixes`, then the report's Required-fixes items verbatim, appended after the ticket body with one blank line between. For a `suite` report the items are those of the `### <id>` group; no group heading is copied.
- Passed tips: carried from the latest Rework's `Source:` line (void after a later `## Re-spec` heading, as `latest_rework` does today), the bounced gate's own entry dropped, and for `acceptance-test` the row's `branchTip` recorded as `review`; for `suite` always `none`. Listed in gate order (review, acceptance-test, suite).
- Bounced tip: the verdict's `tip:` key, or for `suite` the `sha:` key, else the row's `branchTip`.
- Each `criterion: <n>:` rewrites Acceptance criteria item n in place and each `criterion: new:` inserts before the `No INVARIANTS.md regressions` item (else after the last item), all tagged `(rework N)`.
- After the write: `ticket-lint.py --graph <TASK-GRAPH.md>` on the ticket, then `graph.sh set <id> status=rework`, plus `reworkCount=<n+1>` unless `--text` or `--rebase`. `reworkCount` comes from the row (a non-numeric cell counts as 0).
- Prints `rework <id> <N> <reworkCount>` (the count after the call). Exit 0; 2 for usage, a missing ticket file, a missing id, or a `criterion: <n>:` past the list (nothing written, reason on stderr); 3 for a report with no Required fixes (nothing written); 4 for lint errors (section written, row status unchanged, lint errors on stderr). It decides neither the `reworkCap` nor the re-spec threshold.

`scripts/run-pass.py`: delete `rework_sections`, `latest_rework`, `criteria_items`, `apply_criteria` and the `REWORK_HEAD`, `SOURCE`, `CRIT_ITEM` patterns they alone use, and import them from the new script (rework.py) by path (the remaining readers of `latest_rework` for model choice and the delta inputs keep working). `Pass.bounce` keeps the `reworkCap` and `respecThreshold` checks (they read `rework_sections`) and its handoffs, then calls `rework.append` for the rest. Every observable result stays the same: ticket text, row cells, run log lines (`set <id> rework reworkCount=<n>`), the in-memory move and touched-file bookkeeping, and the handoff reasons for no Required fixes, a criterion past the list, and a lint failure. Double-setting the row (once in the new script (rework.py), once in `set_row`) must not occur. `tests/acceptance/test_run_pass.py` keeps its assertions; none is expected to change.

`commands/manage.md` Rework in place: step 1's copy, `criterion:` rewrite and count rules, and step 2's status and `reworkCount` bookkeeping for a review, acceptance-test, or suite bounce become one call, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rework.py" append "$PROJECT_DIR" <id> <report> <gate>` (`--text` for a text-only review bounce, per the Text-only kind), alone in its own Bash call, with the exit table (0, 2, 3, 4) the manager acts on and a pointer to the script header for everything else. The statements that become untrue or duplicate the script: the "Append `## Rework N - <date> (<gate>)`" mechanics, N is the count rule, the copy-verbatim and `criterion:` paragraph, the bump of `reworkCount`, and the "A Rework section the pass driver (`run-pass.py`) wrote has a `Source:` line" paragraph (it becomes a pointer; the delta-base meaning of `Source:` stays stated once where the manager acts on it). The hand-written path for tech-lead via an owner answer, babysit, owner, and rebase gates (Findings with `file:line`, own Required-fixes list, the manager's lint and `graph.sh set`), the Text-only and Rebase kinds' meaning, step 3, and the "cut a new ticket" rule stay. The two other places that tell the manager to append a `(rebase)` Rework or an escalated Rework by hand (Rebases, Auto-merge ESCALATE) keep pointing at the hand-written path. Do not change other `manage.md` sections (siblings own them).

Docs and comments made untrue, listed as a rule plus the sites found: `scripts/run-pass.py` header paragraph "Driver-written Rework" (it states the section format; becomes a pointer to the new script (rework.py)'s header), and `docs/guide.md` where it says review and acceptance-test write the Rework section "itself" on a bounce (check it still names the driver or script as the writer; adjust only if untrue). Re-search `docs/`, `README.md`, `agents/`, `pipelines/`, and `references/` for the section format before finishing; none other was found.

Tests: new `tests/acceptance/test_rework.py` on `ScratchCase` (exemplar `tests/acceptance/test_lock.py`) running the script as a subprocess on a scratch project dir with a ticket, graph, and a verdict-block report. `tests/acceptance/test_run_pass.py` and `test_load_budget.py` / `test_allow_coverage.py` keep passing (the allow rule for `scripts/rework.py` arrives with ENG-246). No migration and no `stateVersion` bump: no state file format changes.

**Out of scope:** `model.py`, `gate-skip.py`, `runlog.py`, `reconcile.py`; lowering `MANAGE_LIMIT`; the Re-spec route and Rebases prose; moving the cap or re-spec threshold decision into the script; any gate without a report (owner, babysit, tech-lead via an answer), which stays hand-written.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Appending to a ticket with K existing `## Rework` sections writes heading N = K + 1 regardless of the row's `reworkCount`, with today's date and the gate; a heading-like line inside a code fence is not counted. A test fails if N is taken from `reworkCount`.
- [ ] The Source line and checklist: a `review` bounce writes `passed tips: none` on a ticket with no earlier Rework, with the bounced tip taken from the report's `tip:` and, when the report has none, from the row's `branchTip`; an `acceptance-test` bounce records the row's `branchTip` as `review`; a later bounce carries earlier passed tips forward but drops its own gate's; passed tips are void after a later `## Re-spec` heading; the report's Required-fixes items are copied verbatim under `### Required fixes`.
- [ ] A `suite` report copies only the items of the `### <id>` group (not another task's group, not the heading), records `passed tips: none`, and takes the bounced tip from `sha:`. A test fails if another task's items are copied or earlier passed tips are carried.
- [ ] `criterion: <n>:` replaces item n in place and `criterion: new:` inserts before the `No INVARIANTS.md regressions` item (after the last item when that anchor is absent), each tagged `(rework N)` with the heading's N; a `criterion: <n>:` past the list exits 2 with the reason on stderr and leaves the ticket and the graph byte-identical. A test fails if a past-the-list rewrite is partly applied.
- [ ] Without flags the row ends `status=rework` with `reworkCount` raised by one, printing `rework <id> <N> <reworkCount>`; `--text` writes a `(<gate>, text)` heading and `--rebase` a `(rebase)` heading, and both leave `reworkCount` unchanged while still setting `rework`. A test fails if either flag bumps `reworkCount`, and the written ticket passes `ticket-lint.py` for each heading form.
- [ ] A report with no Required fixes exits 3 and writes nothing (ticket and graph unchanged); a missing ticket file or unknown id exits 2; a ticket the lint rejects after the write exits 4 with the lint errors on stderr, leaves the section in the file, and leaves the row status unchanged.
- [ ] Driver behavior is unchanged: `run-pass.py` still hands off (without writing) at `reworkCap`, at `respecThreshold`, and for a missing Required fixes, a criterion past the list, and a lint failure, with the same handoff reasons, and a bounce it writes leaves the same ticket text, row cells, and run log lines as before the move. The existing `test_run_pass.py` cases pass with no edited assertion, and the driver sets the row once per bounce.
- [ ] A `commands/manage.md` Rework in place no longer restates the section format, N count, or `criterion:` rewrite rules for review, acceptance-test, and suite bounces; it calls `rework.py append` and states its exit-code handling, keeps the hand-written path for gates without a report, and `test_allow_coverage.py` and `test_load_budget.py` pass. Review reads the prose against `scripts/rework.py`'s header.
- [ ] No INVARIANTS.md regressions

## Open questions

none
