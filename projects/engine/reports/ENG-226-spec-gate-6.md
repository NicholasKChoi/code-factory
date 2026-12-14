# ENG-226 spec gate (round 6)

Read at `origin/main`. ENG-225 was judged from its ticket file and ENG-223 from the graph, since neither is integrated.

ticket-lint reported no errors. Its warnings:
- Seven sibling-overlap warnings (ENG-224, ENG-227, ENG-228 and ENG-231). This ticket only adds a doc paragraph and reads `scripts/drive-end.py`, `bot/board.py` and `lock.sh`. ENG-227 already depends on ENG-225. The overlap is not real.
- One review-only warning on the `docs/guide.md` criterion. That is doc text no test can run, so a reviewer may confirm it.

## Round-4 gaps are closed

- The pause criterion no longer says a pass after a pause changes the class. It now matches ENG-225: pass lines after a pause keep class `pause` while `end` is `running`, and `reason` holds the last `paused until` text. A `running` log whose class is not `pause` posts nothing. The pause-then-pass case has a criterion.
- Scope has a "Design follow-up (respec 2)" section. It says the manager updates `design/M5.md` before the ticket starts: the Contracts row for `drive_end_sweep(project, board, transport, started, record)`, the record shape with `interrupted`, and the start-time baseline.
- `design/M5.md` still shows the old signature at line 30 and the old record shape at line 106. The ticket assigns the edit to the manager. Make that edit before launching the implementer.

## Checks

- Grounding: `request_loop`, `start_up`, nested `start_board`, `STATE_DIR`, `write_alive`, `TEXT_MAX`, `ask`'s `allowed_mentions`, `board.parse`, `is_open`, the `thread` field and the `handoff` kind all exist at `origin/main`. New names are marked new.
- Criteria are testable. Each sweep case runs through the subprocess harness with a fake transport. The failure, restart, write-failure, unlistable-directory, cap and event-loop cases each name what fails the test.
- Open questions: none. The invariants field is consistent with the criteria.
- Contracts match the ENG-225 ticket: `End` fields, `summarize(log, board)`, `DriveEndError`, and the `notify` table.
- Size is about 250 lines, under the limit.
- Risk `high` is right. It touches the bot's request loop and drive-end handling and posts to the owner. Every hotspot has a failing-test criterion:
  - post-then-record order (6)
  - restart posts nothing (1)
  - repost loop on write failure (7)
  - the sweep fails alone (13)
  - the event loop is not blocked (14)
  - the mention is limited to the owner (16)
  - the cap and the mention (11)
  - atomic file write (12)
- Docs: the `docs/guide.md` rows and the "Answering questions from Discord" section, the module docstrings, and the `fake.py` header are all in Scope. Tests that pin the changed calls (`StartupTest`, `RequestLoopTest`, `test_take_request.py` `DRIVER`) are covered by Scope's rule.
- Rule exceptions: none added. On merge `none` is correct. Unverified assumptions list the Discord behaviors the fakes cannot check.

## Notes

- The `design/M5.md` edit above must land before the implementer starts. Otherwise the implementer and review check contracts against a stale design.

## Verdict
verdict: READY
