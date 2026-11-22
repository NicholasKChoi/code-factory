# ENG-134 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-134-drive-cost-and-retro-metrics.md

## Summary

"Add drive-cost.py and the retro's drive cost metrics": Feature, M3, component scripts (also touches agents/retro.md), risk standard, about 220 business-logic lines (script about 200), depends on ENG-131 (its base allow rule `Bash(python3 $scripts/drive-cost.py *)` and the upgrade.md lookup lists). It covers M3.6 through design C5 and C7. Scope: the new `scripts/drive-cost.py` (CLI, window, the log lines it reads, the passes and sessions counts, transcript lookup, attribution rules 1-7, output, exits 0/1/2); `agents/retro.md` Gather step 6, the Previous column rule, what the retro does when the script fails, and four Metrics rows; the `drive-cost.py` clause in `commands/upgrade.md` "What each missing rule costs" (the retro runs only interactively, so the clause covers an approval prompt, not a drive-pass denial); the guide's `RETRO` flow-table row; `tests/acceptance/test_drive_cost.py`; CHANGELOG. The 18 criteria cover the per-model split and its sum, each W weight and the cache fallback, deduplication by message id, a zero-W model going to the manager, no `cost-state` and missing-transcript cases, `session=None`, agent-type mapping, the ticket split and `per ticket`, window edges and defaults, the sorted-first transcript lookup and `CLAUDE_CONFIG_DIR`, the exit codes, 4-decimal output, allow coverage, the retro prose (review reads it), and a recorded run on the real 2026-11-16..21 logs against the milestone baseline.

The plan's proposed answers to design questions 11-14 are adopted into Scope:
- 11: each `message.id` counts once per transcript, using its last record's usage.
- 12: a model with zero W across the whole session goes to `manager`.
- 13: `passes` counts `pass <n>:` lines. `sessions` counts distinct ids. A `session=None` line counts as a pass, and its cost goes to `unattributed`.
- 14: retro file dates come from the first `YYYY-MM-DD` or `YYYYMMDD` in the name. With no `retro.lastRun`, the script runs without `--since`.

Two small fallbacks the design leaves open are fixed in Scope:
- No `idPrefix` in PROJECT.md sends every agent to ticket `-`.
- When the script fails, the retro shows `-` in the cost rows and names the error.

## Diagrams

One Mermaid flowchart, because the change crosses components: drive-loop.sh logs, Claude Code transcripts, PROJECT.md, drive-cost.py, retro, retros/ Metrics. It is not a core control loop.

## Verified against real data

- All 111 sessions in the engine drive logs for 2026-11-16..21 have a transcript under `~/.claude/projects/-home-choin-git-code-factory/` with a `cost-state` record.
- Agent `.meta.json` carries `agentType` and `description`, for example `general-purpose` with "Simplify ENG-079 batch".
- In assistant usage, the cache split fields are `cache_creation.ephemeral_5m_input_tokens` and `ephemeral_1h_input_tokens`. The ticket names these real field names, not the design's shorthand.

## Open questions

none

## Overlap

These tickets are in flight or drafted. Rebase onto whichever merges first. No dependency is needed beyond ENG-131, and no open ticket deletes code this one adds.
- ENG-131 (draft, the dependency): allow.sh rule, the same upgrade.md costs sentence, init.md, the guide's `LOOP` row, CHANGELOG.
- ENG-123 (in_progress): upgrade.md Permissions (the same costs sentence), allow.sh, the guide's flow table, CHANGELOG.
- ENG-128 (in_progress): guide, CHANGELOG.
- ENG-132 (draft): upgrade.md, guide, CHANGELOG.
- ENG-129 (in_progress): CHANGELOG only.
- ENG-130 (needs_spec): CHANGELOG and the guide.

## Lint

The ticket is `standard`, so spec-gate runs on it and I skipped the item 1-15/17 self-check. `ticket-lint.py --graph --spec origin/main` exits 0. I fixed three path warnings about the not-yet-existing `drive-cost.py` and `pass-context.sh` by marking them as new. No scratch checkout was made.
