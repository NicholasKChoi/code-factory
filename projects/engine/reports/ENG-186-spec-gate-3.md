# ENG-186 spec-gate report 3

Ticket-lint (graph and spec at origin/main) printed no errors or warnings. Read at origin/main: scripts/pass-context.sh, scripts/drive-loop.sh, scripts/run-pass.py, commands/manage.md (Context cap checkpoints, Batch gate), docs/guide.md, tests/acceptance/test_drive_loop.py, INVARIANTS.md.

## Notes

- Grounded: pass-context.sh `check <unit>` exit 3, `.cap` marker, and off rule match the ticket's description. `SessionLaunchTest.test_session_flags_and_env`, `PLUGIN_LIST_CASES` (its "None: no --settings" column), and the driver case building `want` (test_drive_loop.py ~1464-1468) all pin the `--settings` value; Scope's rule for existing tests covers them. Note `test_session_flags_and_env` reads `json.loads(settings)["enabledPlugins"]`, which will no longer exist when no other plugin is enabled; the implementer must handle that in the edit.
- Batch gate check: gate steps are simplify (a skill, not an agent), suite, tech-lead, so the agent set does not cut a gate mid-way. Fine.
- The `Agent` tool name and `--settings` hook merging are listed under Unverified assumptions; the matcher should also cover the older `Task` name if cheap, but this is not blocking.
- docs/guide.md and manage.md are the only stale docs found (grep for "enforce", PreToolUse found nothing else). drive-loop.sh header lines 22-26 and 73-74 are named in Scope.
- Risk standard is right: no criticalPaths symbol is touched.

## Spec gaps

- Scope (drive-loop `CODE_FACTORY_DRIVE_CLAUDE_ARGS`) and Acceptance 6 - the script driver (`scripts/run-pass.py`) launches each agent as its own top-level `claude -p --agent code-factory:<agent>` session, not through the `Agent` tool, and `run_driver` in drive-loop.sh exports no `CODE_FACTORY_DRIVE_STREAM` or `CODE_FACTORY_DRIVE_CONTEXT_CAP` (only `CODE_FACTORY_DRIVE_PASS` and the args). The hook in those sessions would therefore see the cap as off and allow everything, so adding it to the driver args is dead work and its test proves nothing about enforcement; an implementer must guess whether to also export the stream and cap env to the driver (which has no manager context to cap) - proposed fix: drop the driver args from Scope and from Acceptance 6 (limit the change to `run_claude`), or state that the driver is deliberately unenforced and why; if the owner wants driver enforcement, that is a separate design question. [owner]
- Scope (Docs/Tests bullets) - the Docs bullet and the Tests bullet run together ("...same statement.- Tests:"), so the Tests bullet is not a separate item - proposed fix: split them into two bullets. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=1 mechanical=1
