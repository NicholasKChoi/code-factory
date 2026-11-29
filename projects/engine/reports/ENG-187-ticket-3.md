# ENG-187 re-spec 1 (ticket-3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-187-deny-background-agent-launches-in-drive-pass.md

Owner answered Q181 (option B): ENG-186 covers only `run_claude`. ENG-187 now matches.

- Scope: the hook is added only to the `run_claude` `--settings` value. The driver is not touched.
- Tests bullet: only tests pinning the `run_claude` `--settings` value change. The driver-args test keeps its assertion, and the bullet no longer assumes ENG-186 edits it.
- Criteria 4 and 5 are tagged (respec 1) and narrowed to `run_claude`.
- Out of scope now lists the script driver (`run_driver`, `scripts/run-pass.py`, `CODE_FACTORY_DRIVE_CLAUDE_ARGS`) with ENG-186's reason: each driver agent is its own top-level `claude -p` session with no `Agent` call to intercept, so enforcement there is a separate design.
- Appended `## Re-spec 1 - 2026-11-29`.
- Lint: `ticket-lint.py` with `--spec` printed no errors or warnings. The base branch `origin/main` was assumed, because no `REPO.md` was found at the project dir.
- Diagram, risk (standard), LOC, dependency on ENG-186, and open questions (0) are unchanged.

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-187-deny-background-agent-launches-in-drive-pass.md
risk: standard
questions: 0
