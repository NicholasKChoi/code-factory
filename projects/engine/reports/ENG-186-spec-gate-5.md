# ENG-186 spec-gate report 5

Ticket-lint (graph and spec at origin/main) exits 0 with no errors or warnings. Both gaps from spec-gate-3 are closed: the driver args are out of Scope with a reason, and the Docs and Tests bullets are separate. Read at origin/main: scripts/drive-loop.sh (lines 22-26, 70-76, 190-235).

## Notes

- ENG-187 still names the script driver's args and needs its own re-spec (already flagged in ticket-4).
- Matching the older `Task` tool name in the hook matcher is cheap but not required.

## Spec gaps

- Scope (drive-loop `--settings`) - in `drive-loop.sh` the driver's `CODE_FACTORY_DRIVE_CLAUDE_ARGS` (`driver_args`, line 209) is built from the same `settings_args` array that `run_claude` uses. Scope says "always pass `--settings` ... in `run_claude`" and puts the driver out of Scope, but never says whether `driver_args` keeps today's settings flags (none when no other plugin is enabled) or picks up the hook too. The driver-args test that builds `want` (test_drive_loop.py, found in spec-gate-3 around lines 1464-1468) and the header sentence at drive-loop.sh line 74 ("the plugin, MCP, and settings flags run_claude gives a session") depend on the answer. The implementer would guess, and criterion 6 ("no other test assertion is edited") could fail or pass by that guess. Proposed fix: state that the hook goes only on `run_claude`'s command line and `driver_args` is unchanged (so the driver tests keep their assertions), and have Scope fix the line-74 header sentence if it stops matching.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
