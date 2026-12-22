# ENG-265 ticket report 2 (Re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-265-script-resolver.md

- Scope: the scripts dir of `plugin.py` is now `os.path.dirname(os.path.abspath(__file__))`, never `Path.resolve()` or `realpath`. The bot's `plugin_cmd` derives its dir the same logical way.
- Unverified assumptions: dropped the symlink clause, since the design settles it. The hook `$.fs.exists` and `create_subprocess_exec` assumptions stay.
- Criteria: added a `(respec 1)` case to `test_plugin.py`. When the plugin root is reached through a symlinked directory, the returned path keeps the symlinked prefix.
- Added `## Re-spec 1 - 2026-12-21`.
- Model checker names (`modelcheck.py`, `test_modelcheck.py`, `test_model.py`): this ticket never names them, so nothing changed.
- Lint: no errors. One warning stands, `review-only` on the hook criterion. The hook `register.ts` has no test harness, and that was already the case before this re-spec.
- Type is unchanged (Feature). No new diagram. No open questions.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-265-script-resolver.md
risk: high
questions: 0
