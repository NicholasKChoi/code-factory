# ENG-102 ticket report 1

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-102-bot-drive-status-slash-commands.md`

Title: Question bot /drive and /status; slash commands run control.py; request consumer and heartbeat. Type Feature, component bot, milestone M2, Risk high (spec-gate runs). Depends on ENG-100, ENG-101. LOC ~160 (slash ~80, run ~80). Criteria M2.1, M2.2, M2.3.

Covered: the five slash commands (defer, `run_control`, 30 s timeout, public followup, 2000 cut, ephemeral owner and picker refusals before defer); `bot.alive` writer; `request_loop` sweep (read, remove, then start; `booted` applies to the first sweep only; error isolation per project; dedup by dir and realpath); `start_boot_drives` return; startup wiring; deletion of `run.filed` and `run.drive_on_answer`; docs (guide slash paragraph and `SLASH` mermaid node, README Discord sentence, CHANGELOG, module docstrings).

Design questions 6 and 7 adopted and stated in Context.

Diagram: a Mermaid flowchart (crosses components) plus a read, act, record note for the sweep.

Open questions: none.

Design choices to check:
- `on_ready` is a closure inside `main`, so the ordering is not unit-testable as it stands. The ticket has the steps from boot drives onward (boot drives, then discovery task, then `request_loop(boards, booted)`) move into a module-level coroutine a test can call with stubs. `write_alive` first and the slash sync stay in `on_ready` and are read in review. Spec-gate may want that tightened.
- The 30 s timeout is held in a module-level value tests can lower. This is an implementer-visible addition the design does not name.
- `README.md` has no slash-command text today. The ticket adds a mention beside the Discord setup sentence and leaves the Quick start block to ENG-103.

Overlap: ENG-103 also edits `docs/guide.md` (session paragraph and the managers quick-start block) and `README.md` (Quick start block). The ticket keeps to different paragraphs, so the second to merge rebases. No other overlap.

`ticket-lint.py --graph ... --spec ... origin/main` exits 0 with no warnings. The spec-gate checklist was skipped as instructed for a high-risk ticket. I made no scratch checkout, and no criterion names a runnable search or mutation command.

Not run: discord.py tests (not installed locally).
