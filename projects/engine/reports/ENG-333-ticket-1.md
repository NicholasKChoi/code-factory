# ENG-333 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-333-drive-notices-digest.md`

Batch quiet drive-end notices into one digest message (Feature, M8.5, component bot, risk high, about 320 lines, no dependencies). The ticket adds `DriveDigest` persisted at `drive-digest.json` in `STATE_DIR`. `drive_end_sweep` posts an interrupted drive, a stop, and a cap at once and drops any pending entry for that log. It holds every other `news_for_owner` End, with the pending entry written before the record. `flush_digest` runs once per full sweep with `DIGEST_QUIET` 900 s and `DIGEST_HOLD` 3600 s. It posts one message with one mention and a deduped `Waiting on you:` list, cut under `TEXT_MAX`. A failed post keeps the pending file. The criteria cover the clock windows, a restart with a pending file, an unreadable file, a deleted log, a project no longer served, the existing-test rule, and the `docs/guide.md` drive bullet. The guide criterion is review-read, which is why lint still warns.

Type: launch Type was Feature, or Chore when the outline changes nothing the owner sees. I wrote Feature, because the owner now sees one batched message.

Diagram: a Mermaid flowchart grouped into read, act, record.

Lint: `ticket-lint.py --graph --spec` exits 0 with one warning (`review-only`). It is on the `docs/guide.md` criterion. That criterion is on doc text, which review reads.

Open questions: none.

Overlap: none found. Siblings A, C, D were not written in this pass, so I did not check them for edits to `bot/run.py`. `ticket-lint.py --graph` printed no `sibling-overlap` warning.

Unchecked: I did not read `bot/tests/test_discord.py` beyond the grep hit at the `start_up` assertion on `request_loop` arguments. That site and the existing tests in `test_drive_end_sweep.py` are covered by Scope's rule, not listed one by one.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-333-drive-notices-digest.md
risk: high
questions: 0
