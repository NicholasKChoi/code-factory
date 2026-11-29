# ENG-186 re-spec report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-186-enforce-context-cap-with-agent-hook.md

- Finding 1 (owner, Q181 option B): ENG-186 is now limited to the `run_claude` session path. The driver args (`CODE_FACTORY_DRIVE_CLAUDE_ARGS`) are gone from Scope, the Tests bullet, and the `--settings` acceptance criterion (the criterion that also covered the driver args, and the one on existing tests). Out of scope now states that the script driver (`run_driver`, `scripts/run-pass.py`) is deliberately unenforced. Each agent there is its own top-level `claude -p` session, so there is no `Agent` tool call to intercept and no cap env is exported. Driver enforcement is a separate design for the manager to file. The LOC estimate was lowered to 20 for the settings assembly. No Docs mention of the driver existed.
- Finding 2 (mechanical): the Docs and Tests bullets are now separate bullets.
- Changed criteria are tagged `(respec 1)`. The ticket had no earlier Re-spec sections, so the new section is `## Re-spec 1 - 2026-11-29`. The `ENG-186-ticket-4.md` file name is only the report counter.
- ENG-187 (`tickets/ENG-187-deny-background-agent-launches-in-drive-pass.md`) was read and not edited. It depends on the dropped driver part. Its Scope adds its hook to the `--settings` value "of `run_claude` and of the script driver's `CODE_FACTORY_DRIVE_CLAUDE_ARGS`". Its criterion says both carry the two hooks. Its Tests bullet also assumes ENG-186 edits the driver-args test. After this change ENG-186 registers no hook for the driver, so ENG-187 needs its own re-spec: drop the driver args, or add a design for them.
- `ticket-lint.py` exits 0 on the ticket.

Overlap: ENG-187 (above).
Open questions: 0.

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-186-enforce-context-cap-with-agent-hook.md
risk: standard
questions: 0
