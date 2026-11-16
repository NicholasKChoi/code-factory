# Simplify ENG-050

Verdict: trimmed. Tip 60427709245ddb1e98ceca9ec319137cd0a19779 -> 4982c175d9f9a3d645486089f47633b7442e1ff8.

Loaded: common.md, REPO.md styleSources, LESSONS.md (fail-closed rule: `report_stale_admin_dirs` is informational
and `clean` still dies on a git failure, so no change needed).

Trim: rewrapped three over-long doc lines (agents/spec-gate.md, agents/ticket.md, commands/manage.md x2) to the
110-column width of the surrounding text. No code changes; no comment-bar violations found in checkout.sh or the tests.

Tests: `python3 -m unittest discover -s bot/tests` OK (71, 18 skipped); the doc-only acceptance file
test_fetch_wording.py OK. Pushed nothing.
