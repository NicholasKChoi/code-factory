# ENG-180 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-180-board-followup-same-thread.md

Summary: "Post a board follow-up question in the thread of the item it follows". Bug, component `bot`, Milestone none, Risk high (`bot/sync.py` is a criticalPath, and `Sync.reconcile` changes thread ownership and ordering; the "No owner answer is lost" invariant applies), about 140 business lines, no dependencies, 0 open questions. It is a bounded fix, so no design is needed.

Root cause: `Sync.reconcile` in `bot/sync.py` posts every item with no `thread` field through `transport.post`, which always creates a thread. It then closes any thread no live item holds, once the manager deletes the answered item. Nothing on the board marks an item as continuing another.

Design in the ticket:
- New optional board field `followup: Q<n>`. The manager sets it, via `commands/manage.md` Owner answers.
- The bot posts the item into the followed item's thread. It finds that thread from the board's `thread` field, else from the inverse of `Sync.threads`, so deleting the followed item before or after the bot reconciles both work.
- The thread is rebound to the follow-up's id and closes only when the follow-up is deleted.
- It falls back to a new thread when the old thread is closed or unknown.
- Scope also covers the Transport protocol and fakes (an in-thread post), the `board.py` field order and validation, `templates/QUESTIONS.md`, `docs/guide.md`, and the `sync.py` docstring.

Migration: INVARIANTS "State upgrades are never skipped" requires one. Scope adds `migrations/013-board-followup.sh` and `stateVersion` 13. It inserts the `followup:` line into the item-shape block of each existing project's QUESTIONS.md, is idempotent, and leaves items alone. No existing migration touches QUESTIONS.md, so this one is new. Say so if you would rather treat the optional field as not needing one.

Existing tests: `tests/acceptance/test_pass_driver_migration.py` `test_listing_headers_and_template` pins `stateVersion: 12` and 012 as the only pending migration. It breaks on the bump, and Scope names it and the rule for similar tests.

Diagram: one Mermaid flowchart (board, bot, and Discord thread hand-off).

Unverified assumptions listed: posting to an archived Discord thread reopens it, and an archived thread is still fetchable.

Overlap: none found with open tickets. ENG-181 (`ci-wait.sh`) is unrelated.

Not run: the scratch-checkout steps, since no criterion names a runnable search or mutation command. The listed tests are new. `ticket-lint.py` with `--spec` against `origin/main` ends with no errors or warnings, after I added two missing invariants and the "New migration" wording. Because Risk is high, spec-gate runs, so I did not run the low-risk self-check.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-180-board-followup-same-thread.md
risk: high
questions: 0
