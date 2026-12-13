# ENG-226 spec gate (round 4)

Read at `origin/main`. ENG-225 was judged from its ticket file (`.../tickets/ENG-225-drive-end-classify.md`) and ENG-223 from the graph, since neither is integrated.

ticket-lint reported no errors. Its warnings:
- Seven sibling-overlap warnings (ENG-224, ENG-227, ENG-228, ENG-231 on `docs/guide.md`, `bot/board.py`, `lock.sh`, `scripts/drive-end.py`). The ticket only edits a doc paragraph or reads the others, so the overlap is not real. ENG-227 is the only sibling that reads `scripts/drive-end.py`, and it already depends on ENG-225.
- One review-only warning on the `docs/guide.md` criterion (97). That is doc text no test can run, so a reviewer may confirm it.

Checked clean:
- Grounding: `request_loop`, `start_up`, `start_board` (nested in `main()`), `write_alive`'s temp-file-plus-`os.replace`, `STATE_DIR` with `expanduser`, `DRIVE` and `LOCK`, `TEXT_MAX`, `ask`'s `allowed_mentions`, `board.parse` and `is_open`, the `HEADING` and `kind: handoff` fields, the `# <title>: Questions` heading, and the `docs/guide.md` rows all match.
- The three respec-1 gaps from round 2 are closed: the write-failure, slow-`ended`, and unlistable-`reports/` criteria exist; the header cap is specified; the `start_up` wiring is stated.
- Risk `high` is right. Hotspots each have a failing-test criterion: post-then-record order (6), restart posts nothing (1), repost loop on write failure (7), sweep fails alone (13), event loop not blocked (14), mention limited to the owner (16), cap and mention (11), atomic file (12).
- Docs search: guide rows for `run.py`, `discord_transport.py`, `fake.py`, the "Answering questions from Discord" section, and the module docstrings are all listed. Tests pinning the changed call are `StartupTest` and `RequestLoopTest` in `bot/tests/test_discord.py` (lines ~566-600 and ~699) and `tests/acceptance/test_take_request.py`; Scope's rule covers them.
- No rule exceptions added; On merge `none` is right.

## Notes

- Criterion 97 forbids a guide statement ("the bot reaches the owner only through item threads") that the guide does not hold today; the rows that go stale are "one thread per item". Reword it to the rows Scope names.
- Criterion 95 ends "which the implementer lists"; Scope's rule is enough, so drop the list wording.
- `reason` already carries the paused-until text for class `pause` (ENG-225), so the sweep need not re-read the log for it when the class is `pause`.

## Spec gaps

- Scope, notice text (pause) and acceptance criterion 3 - both say a pause posts "also when the log's class is no longer `pause` because a pass ran after the pause", and that the sweep reads the last `paused until` line "since `cls` is no longer `pause` once the drive resumed". This contradicts ENG-225: a `paused until` line followed only by pass lines is still class `pause` while `end` is `running`, so a pass after the pause does not change the class. The classes that do replace `pause` (`wait`, `drained`, `nochange`, `none`, a later `stopped`) all have `notify` false for `running`, and the sweep posts only when `notify` is true. So the criterion's case cannot post, and an implementer would either ignore `notify` for pauses (a stale post, against the design row) or write a test that cannot pass. Proposed fix: drop the "class is no longer `pause`" clause from Scope and criterion 3. State that a pause post takes its time from the last `paused until` line (`reason` already holds it while the class is `pause`), and that a `running` log whose class is not `pause` posts nothing even if `pauses` grew. Add one test case: pause, then a pass line, then a sweep, which posts once with the last pause's time.
- Scope, notice record holder and `drive_end_sweep` - `design/M5.md` Contracts (line 30) names `drive_end_sweep(project)`, and "Notice record and message" (line 106) gives the record shape `{"ended", "pauses"}`. The ticket changes the signature to `(project, board, transport, started, record)` and adds `interrupted` to the record. It never says the design must change with it. The design is the source an implementer and tech-lead check contracts against, so the mismatch stays a gap until one of them moves. Proposed fix: say in Scope that `design/M5.md` Contracts line and the record shape and sweep row are updated to match (the manager edits the design as a follow-up), or have the manager apply the design edit before the ticket starts.

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=0
