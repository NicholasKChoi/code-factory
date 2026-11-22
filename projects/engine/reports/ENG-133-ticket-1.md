# ENG-133 ticket report 1

**File:** `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-133-drive-loop-run-claude-cap.md`

## Summary

"Launch drive-loop sessions through run_claude with plugin-only flags and a context cap". Feature, M3, component scripts, Risk high (it changes the drive loop's control flow: a cap pass counts as changed, and two unchanged cap passes in a row stop the loop). About 135 business-logic lines: `scripts/drive-loop.sh` about 120, plus `commands/manage.md` Fresh-session loop and the `docs/guide.md` drive-loop paragraph. Depends on ENG-131 (a draft sibling, so I read its ticket for `pass-context.sh`, the marker contract, and the `REMOVED_VARS` entries, and dropped the fixture item from this ticket). Covers M3.1: plugin-only launch and the cap hit, ended and logged.

What the ticket specifies:
- Cap validation happens before any lock: default 120000, `0` off, floor 100000, exit 2 with the design's message.
- Header line gains `context cap <n|off>`.
- `settings_args` is built from the existing single `plugin list` parse, and `--strict-mcp-config` moves into `run_claude` (Q4).
- `run_claude` sets the C1 flags and env.
- Marker handling: removed before each session; a non-regular path gets the `issue:` line; after the session the marker's content is read.
- `summarize` adds the `context=` top-level peak and the `init` extras check, with `@builtin` sources skipped (Q3).
- New log lines: `cap:`, the `capped` counter and its stop, the over-cap-without-marker `issue:`, and the extras `issue:`.
- Tests run end to end through the real `pass-context.sh`, with the stub flushing its events first (Q5).
- Docs and CHANGELOG are updated. I own the guide's drive-loop paragraph, and Source carries GitHub issue #153.

Criteria cover:
- argv and env flags, the plugin-list fallbacks, and the cap validation boundaries.
- The end-to-end cap hit, the `capped` count and its resets, and cap ordering before the forced-pick skip branch.
- A failed pass with a marker, a stale marker, and a directory marker.
- The over-cap `issue:` line on, and none with the cap off.
- The peak: top-level max, not the last event, not a sub-agent event, no output tokens.
- Extras with builtins excluded; existing tests kept; docs and CHANGELOG.

Decisions the ticket makes that the design does not:
- An empty cap env is treated as unset, matching the script's other knobs.
- A marker symlink counts as not a regular file.
- A marker with unparseable content still counts as a hit and logs the peak and the loop cap.
- A failed pass leaves `capped` unchanged.

## Diagrams

One Mermaid flowchart with read, act, and record phases. It covers both triggers: the core control loop, and the crossing between `drive-loop.sh`, the claude session, and `pass-context.sh`.

## Open questions

none. Design questions 3, 4, and 5 are adopted as proposed.

## Overlap

- ENG-131 (dependency): different sections of `commands/manage.md` and `docs/guide.md` (flow table `LOOP` row vs the drive-loop paragraph), plus `CHANGELOG.md`.
- ENG-123 (in_progress): `commands/manage.md` Rebases, the `docs/guide.md` flow and agents tables, `CHANGELOG.md`.
- ENG-128 (in_progress): `commands/manage.md` Handoffs and Question board, and a different paragraph of the same `docs/guide.md` section.
- ENG-129 and ENG-130: `CHANGELOG.md` only.
- No in-flight ticket touches `scripts/drive-loop.sh` or `tests/acceptance/test_drive_loop.py`. The outline C and D tickets build on this one; C's discovery session calls `run_claude`.

## Checks

- `ticket-lint.py --graph ... --spec ... origin/main`: clean. The first run flagged `pass-context.sh` as not at the base; it is now marked as new from ENG-131.
- Criteria name no search or mutation command.
- The quoted base text matches `origin/main` `9920532`: the guide paragraph opening "To keep a project moving without a terminal" and "until one changes nothing", the `CHANGELOG.md` entry for `9920532`, and `control.py`'s pass-line regex.
- High risk, so spec-gate runs and the low-ticket item checklist was skipped.
- No scratch checkout was made.
