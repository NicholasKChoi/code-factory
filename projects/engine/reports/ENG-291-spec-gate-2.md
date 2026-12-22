# ENG-291 spec-gate report

Ticket lint: no errors. Warnings are all `sibling-overlap` with other M7 port tickets over `commands/manage.md`, `commands/upgrade.md`, `drive-loop.sh` and `test_drive_loop.py`. The M7 design's port rule names these hub files and says to rebase mechanical conflicts with no `dependsOn`, so they are fine.

Checks made at `origin/main`:
- `pass-context.sh` exists. The header, usage line, stderr lines, `^[0-9]+$` cap check and boolean-as-0 `count()` match what the ticket describes.
- `commands/manage.md` lines 231-245 hold six `check <unit>` calls plus the header mention. `commands/upgrade.md:69`, `agent-cap-guard.sh` lines 25, 31 and 69, `drive-loop.sh` lines 40 and 246, and `test_drive_loop.py` lines 85 and 1025 all name `pass-context.sh`.
- The `PromptCallTest` filter at `test_pass_context.py:213`, `SCRIPT` at line 9, and `AllowRuleTest` at line 231 are all named in Scope.
- The ticket's claim that no other file names the script holds. No other docs, templates, agents or pipelines name it.
- `test_agent_cap_guard.py` imports only `CAP`, `OLD_MARKER`, `sub_agent` and `top`, which Scope keeps.
- `allow.py` already emits both forms for `pass-context`.
- Acceptance criteria are all observable outcomes. The size is about 90 lines, risk `standard` fits, and there are no open questions or rule exceptions.

## Notes
- Scope says `AllowRuleTest`'s expected rule becomes the `python3` form "once `allow` emits it", while step 4 says `allow` already emits both forms. The implementer should simply assert the `python3` rule.
- A cap of more than 4300 digits makes Python's `int()` raise `ValueError`. The `.sh` heredoc has the same limit, so the port keeps it. This is not a gap.

## Verdict
verdict: READY
