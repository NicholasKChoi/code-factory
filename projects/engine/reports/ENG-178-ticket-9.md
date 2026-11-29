# ENG-178 ticket 9 (re-spec 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-178-drive-resume-after-interactive.md

## Summary

Re-spec 3 of "Resume the drive after an interactive manager releases the lock" (Bug, scripts and bot, risk high, about 105 business LOC, up from 85, no dependencies). It folds in the review-8 spec gap. The cause: Scope pinned the request content to `control.py write_request`'s `at=`/`source=` lines, and `bot/run.py take_request` always starts `--from-answer` alone. So a `--lean` loop that yields or defers would resume as a full drive. I decided the fix myself, with no owner question:

- **Lean field**: a `--lean` loop's request carries `lean=yes` at all three exits. `take_request` adds `--lean` when it sees that line. A request without the line, or with content that does not parse, starts `--from-answer` alone, as today. `control.py` stays unchanged, and the M2 design already names `lean=yes` as an additive key.
- **No downgrade**: a full request supersedes a lean one. A loop without `--lean` replaces the request atomically, as today. A `--lean` loop creates its request with one atomic no-clobber operation, so a waiting `/drive` or answer request is never downgraded to lean. Finding the path already taken counts as success.
- **Write failures**: the non-blocking note is folded in. A failed request write prints a stderr line naming the request path and exits non-zero, and that line lands in `drive-loop.log`.
- **Overclaiming sentences**: the Docs Scope covers the guide's Manager locks sentence ("starts it again"), the `driveOnAnswer` paragraph, and the `--lean` paragraph. The other Scope covers the `drive-loop.sh` header's Drive request paragraph and the `request_source` docstring, whose "content is only logged" becomes untrue.
- **New criteria**: three `(respec 3)` criteria:
  - a lean loop resumes lean, and a request without the field never starts lean;
  - a full request is never downgraded, and a full write replaces a lean request;
  - a failed write is reported.

  The docs criterion also gains a lean clause.
- **Existing tests**: tests that pin the non-lean `source=drive-loop` content and `test_control.py`'s content keep their assertions.

Branch tip 8183806 stands. It gains the lean field and read, the no-clobber create, the failure line, and their tests.

Diagrams: the existing sequence diagram is kept. Its start edge now shows `--lean` for a `lean=yes` request, and its write edge shows the lean no-clobber create.

Open questions: none.

Overlap: none with open tickets. Designer follow-up for the manager to route: `design/M2.md` Drive request file says "The bot uses them only in its log line". That stops being true once `lean=yes` is acted on. The ticket's Out of scope now names it as designer-owned.

Lint: `ticket-lint.py --spec` printed one warning, `review-only` on the docs criterion. It stands because that criterion covers `docs/guide.md` and header-comment prose, text no test can run. Every runnable new criterion names a test that must fail.

Searches run: readers of the request content (`bot/run.py request_source` and `take_request`; `tests/acceptance/test_control.py` REQUEST regex; `bot/tests/test_discord.py` request flags and content; the `mv` shim and content regex in `tests/acceptance/test_drive_loop.py`), guide and header sentences on resume and lean, and `commands/`, `agents/`, `references/`, `pipelines/`, and README for request statements. No prompt states the resume mode, so no prompt is edited.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-178-drive-resume-after-interactive.md
risk: high
questions: 0
