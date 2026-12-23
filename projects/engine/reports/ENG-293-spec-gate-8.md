# ENG-293 spec-gate report 8

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-293-port-discovery.md (Re-spec 2, risk standard)

## Notes

- `ticket-lint.py` reports no errors. Its only warnings are `sibling-overlap` against ENG-292, 294, 295, 302, 303, 304, 305, and 307. They come from the M7 plan running per-script ports in parallel, and each port edits only its own script's call lines.
- Item 13: the base `scripts/discovery.sh` matches the ticket's quoted text. Usage errors name `discovery.sh`. `unknown command: <cmd>` names no script. The `gh failed` and `unexpected gh output` lines name the script. The `due exited` log line is at `drive-loop.sh:674`. The plugin_files list at `drive-loop.sh:156` holds `discovery.sh`. `next.py` lines 67-68 name `discovery.sh due`. Re-spec 2's criterion 5 now agrees with all of this.
- Item 11: a `git grep discovery.sh origin/main`, excluding the frozen `migrations/`, finds `agents/discovery.md`, `commands/manage.md`, `commands/upgrade.md`, `pipelines/discovery.md`, `scripts/drive-loop.sh`, `scripts/next.py`, and the tests `test_allow_coverage.py` (synthetic linter input, which the ticket keeps), `test_discovery.py`, and `test_drive_loop.py`. Scope names every one.
- Items 4, 5, 8, 9, 12, 14, and 15: the Invariants field is populated. Contracts follow the design. On merge is `none`. Unverified assumptions list the subprocess, `sys.path[0]`, and `python3` behavior. The sibling overlaps are not removal overlaps. Items 10 and 16 do not apply to this ticket. Risk `standard` is fine, since it touches no critical path and no strong-model trigger.
- Item 17: the ticket adds no rule exception.
- Item 2: criteria 1-10 are test-confirmable. Criterion 11 is text, so review confirmation is allowed. The model cases are named by rule, with state and input ids left to the implementer.
- Item 6: the LOC estimate is 140, well under the limit.

## Verdict
verdict: READY
