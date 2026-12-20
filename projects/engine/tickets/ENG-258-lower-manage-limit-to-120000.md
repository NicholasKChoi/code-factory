# ENG-258: Lower MANAGE_LIMIT to 120000 after trimming any remaining shortfall

- **Type**: Chore
- **Component**: commands
- **Milestone**: M6
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 1 (the `MANAGE_LIMIT` constant; the rest is `commands/manage.md` prose trimmed only when a shortfall remains, no business logic)
- **Depends on**: ENG-246, ENG-247, ENG-248, ENG-249, ENG-250, ENG-251, ENG-252, ENG-253, ENG-254, ENG-255, ENG-256, ENG-257
- **On merge**: none
- **Source**: M6 plan outline J; criteria M6.1, M6.5 (design/M6.md, Behavior rules and the byte target table); GitHub issue #308

## Context

`commands/manage.md` was 178,119 B at `c04359b`; M6.1 caps it at 120,000 B. Every other M6 ticket shrinks the sections it owns, so `test_load_budget.py` stays green at the old `MANAGE_LIMIT` of 180000 until this last ticket ratchets it. This ticket measures the file once all dependencies are integrated, trims what no other ticket owns if it is still over, sets the limit, and runs the full acceptance suite once.

## Scope

This changes no behavior the owner or a user sees: the only edits are the `MANAGE_LIMIT` value and, if needed, `commands/manage.md` prose that restates a rule stated elsewhere. Pre-existing tests keep their assertions.

1. Measure `commands/manage.md` in bytes at the branch tip with every dependency integrated (`wc -c`, not characters).
2. If it is over 120,000 B, trim until it fits, only in the sections no other M6 ticket owns (by heading, at base `c04359b`): `## Plugin script calls`, `## Owner questions` (outside `### Question board`), `## Commits`, `### Final summary` outside its Needs you decline rule, `## Rules`, and `## Mode: status`; plus any rule left stated twice between sections other tickets edited (keep the statement where the rule is acted on, point from the other place). A passage is cut only when a script header, an agent, or another `manage.md` statement still holds the rule; search `agents/`, `pipelines/`, `references/`, `docs/`, `README.md`, and other `commands/` files before cutting. Keep every heading (other files cite them by name), keep every `bash` fence a call shape `test_allow_coverage.py` accepts, and write paths as `${CLAUDE_PLUGIN_ROOT}/...`. Never trim by moving prose into another Markdown file, and never delete a rule only `manage.md` states.
3. Set `MANAGE_LIMIT = 120000` in `tests/acceptance/test_load_budget.py`; its ratchet comment stays unchanged.
4. Run the full acceptance suite (`commands.acceptance`) once, under `timeout`, and record the command and result in the report, with the before and after byte count of `manage.md`.

Condition for a split: the sections in item 2 hold about 13 KB, so a shortfall is expected to be small. If, at the dependencies' integrated state, `manage.md` is more than about 3 KB over 120,000 B, do not trim here: report that the trim needs its own ticket ahead of this one (and stop with only the measurement), so the limit change stays a one-constant change. The ticket author for that split names the sections to cut.

Docs the change could make untrue: the search over `README.md`, `docs/`, `agents/`, `pipelines/`, and `references/` for `MANAGE_LIMIT` and "180000" and for the 180 KB budget finds only the test's own constant and comment. The implementer repeats the search and fixes any statement that quotes the old limit or cites a cut passage.

**Out of scope:** any section another M6 ticket owns (Batch gate, Rebases, Auto-merge, babysit, Open-PR pass, Backlog intake, `run` step 0, Rework in place, Gate order, Risk and model choice, Run log, Files, Load state, New project, Manager lock, Driver handoff, Question board, Mode drive, Fresh-session loop, Mode next, Checkouts) except deduplicating a rule they left stated twice; any script change; changing the ratchet comment; moving prose into another Markdown file.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `commands/manage.md` is at most 120,000 bytes, and `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` passes with `MANAGE_LIMIT` at 120000 (the test fails if the file is over the limit or the limit is left at a higher value).
- [ ] The full acceptance suite (`commands.acceptance`) passes, with no test assertion edited, and `python3 -m unittest discover -s tests/acceptance -p 'test_allow_coverage.py'` passes (M6.5).
- [ ] Any trim keeps every heading and every rule that only `manage.md` states: for each cut passage the report names the script header, agent, or earlier `manage.md` statement that still holds the rule (review checks the list against `agents/`, `pipelines/`, `references/`, and `docs/`).
- [ ] No behavior change: `scripts/`, `agents/`, `pipelines/`, `references/`, `bot/`, and `tests/` have no diff other than the `MANAGE_LIMIT` constant.
- [ ] No INVARIANTS.md regressions

## Open questions

none
