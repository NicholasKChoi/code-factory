# ENG-226 review 8

- Branch `eng-226-bot-drive-end-post`, tip 1883f12211160920510cc7f75a92b398ada030b1, base `origin/main` (f0f3f89, which holds ENG-225 and ENG-223). This is a full first review, not a delta.
- Scratch: `review-eng-226-bot-drive-end-post`. Diff: `git diff origin/main...HEAD` (6 files, +828/-20).

## Blocking findings

1. `bot/run.py:449` (`state_of`) with `bot/run.py:574` (`record.set(path, state_of(end))`) - correctness - an `interrupted` log is posted again every time a later drive runs in the same project.
   - Why it happens: drive-end's `end_of` (`scripts/drive-end.py:93-99`) returns `running` for any log with no `ended` line while any `drive-` lock of the project is live. It does not check whether this log's own drive holds that lock.
   - The trace: a drive crashes and the sweep posts `interrupted`, recording `interrupted: true`. The owner starts a new drive, which takes the lock as `drive-<host>-<pid>-<ts>` (`scripts/drive-loop.sh:174`). The crashed log now summarizes as `running`, so the sweep records `interrupted: false`. When the new drive ends and the lock is released, the crashed log turns `interrupted` again and `news_for_owner` posts it a second time. This repeats with every later drive, for every crashed log in the project.
   - A bot restart makes it worse. A restart during a live drive records every old crashed log quietly as `running`. When that drive ends, each one posts `interrupted`.
   - Reproduced with `/tmp/review-ENG-226/probe.py`: real `drive_end_sweep`, `NoticeRecord` and `FakeTransport`, with `drive_end.live_drive_lock` toggled to stand in for a second drive's lock. Posts per step: crash noticed 1; again 1; new drive holds the lock 1, and the record turns to `interrupted: false`; new drive ended 2.
   - Why it matters: the owner gets a stale "drive interrupted" ping on the phone after every drive. That breaks the ticket's "repeated sweeps of a log that stays interrupted post nothing more" and the design's "at most one post per end". Every crashed log is also summarized, with a `lock.sh status` subprocess, every 5 s for good.
   - Direction: the code follows Scope rule 2 to the letter ("`ended` and `interrupted` each true exactly when the end is that value") and rule 1 ("the state it holds now"). Fixing it needs a spec decision, under Spec gaps below. Then add the case with `criterion: new:` (an interrupted log that turns `running` while another drive holds the lock, then `interrupted` again, posts once).
2. `docs/guide.md:357` - contract (text) - the new paragraph says "It stays silent when a drive yields to an interactive session, ends with nothing new on the board, or is still running".
   - The code contradicts it twice:
     - A running drive that pauses for the usage limit posts (`news_for_owner` with `notify` for `running`/`pause`; acceptance test A:272).
     - A drive that ends by `stop` or `cap` with nothing new on the board also posts (drive-end `owner_needed`).
   - Facts to keep:
     - silent on a yield to an interactive session;
     - silent on an end with nothing new on the board (other than a stop);
     - silent while running (other than a usage-limit pause);
     - silent for drive logs last written before the bot started.
   - Replacement for the sentence: "It stays silent when a drive yields to an interactive session, ends without a stop and with nothing new on the board, or is still running without a usage-limit pause, and for drive logs last written before the bot started."

## Acceptance criteria

| # | criterion | verdict | evidence |
|---|-----------|---------|----------|
| 1 | Old logs recorded silently; restart silent | pass | A:238. Its restart row uses a start time before the logs' mtime, so only the record keeps the run quiet. |
| 2 | Post-start ends post once; the right ones post | pass | A:253, a table over stop, interrupted, yield, drain and running, across 3 sweeps. |
| 3 | Each pause posts once with its own time; pause then pass; non-pause running is silent | pass | A:272 |
| 4 | Interrupted then ended posts again only when it notifies | pass | A:287. The case where it stays interrupted holds within that test; finding 1 is a different path to a repost. |
| 5 | A summarize failure keeps the record and retries; other logs still run | pass | A:317 |
| 6 | A post failure keeps the record and retries once | pass | A:338 |
| 7 | A failed record write posts once and logs once | pass | A:346 |
| 8 | A deleted log is dropped; an unlistable dir keeps its entries | pass | A:354 |
| 9 | Two projects, one post each, own title (heading or folder) | pass | A:305 |
| 10 | List order, URLs, dedup, missing id, no thread, no empty section, overflow k | pass | A:400, A:425 |
| 11 | Overlong reason or title fits, keeping the mention and title | pass | A:439; `notice_head` arithmetic checked: the cut text is exactly `budget`. |
| 12 | Record under XDG/HOME whatever TMPDIR is; unparseable file; interrupted write | pass | A:456, A:468, A:477 |
| 13 | A raising sweep or a missing transport does not stop requests or the heartbeat | pass | A:370; `run.py:603-609` has its own `try`. |
| 14 | summarize runs off the event loop | pass | A:386 (ticker gate); `asyncio.to_thread` at `run.py:562`. |
| 15 | start_up mapping, start time and record; old-argument request_loop runs no sweep | pass | D:599-631, D:633, A:392. `RequestLoopTest` is untouched. |
| 16 | `post_message` send arguments, `allowed_mentions` and thread URL; FakeTransport records | pass | D:176; `FakeTransport.messages` is used by every acceptance case. |
| 17 | guide rows and paragraph | fail | Rows pass. The paragraph's silence sentence contradicts the code (finding 2). |
| 18 | No INVARIANTS.md regressions | pass | See below. |

## Invariants touched

- **No owner answer is lost** (`bot/**`): holds.
  - The sweep step runs after `take_request` under its own `try/except Exception` (`run.py:603-609`).
  - Board sync `watch` tasks are untouched.
  - summarize runs in a worker thread, so it does not block the event loop.
  - See the note on an unbounded `lock.sh` call below.
- **Merging stays gated**: holds. The bot loads `scripts/drive-end.py` by path, and no `gh` call is added.
- **State upgrades are never skipped**: not touched. `drive-notices.json` is per-user, outside the state dir, and no REPO.md field changes.
- spec-checklist "Every Discord answer path writes QUESTIONS.md": no answer path changed. The sweep only reads boards through `boardlib.parse`.
- LESSONS per-user state (bot/**): the record is at `STATE_DIR/drive-notices.json`, tested with two TMPDIRs (A:456).

## Mutation record check

- `mutation-items.sh` over `origin/main..HEAD` gives `at 1883f122... 03be150d24c5b055`. The newest implementer report (7) quotes the same hash, and no acceptance-test report exists.
- Every printed item has a row whose failing `file:line` is its own assertion: 18 D items and all A items, rows and claim rows for each test name included.
- No missing rows.

## Pre-existing tests edited

- `StartupTest.test_heartbeat_first_boot_drives_before_the_request_loop`: new stub returns and new assertions. Its existing call-order assertions are unchanged. This is allowed by the ticket's Scope rule for tests that pin the `start_up` call shape.

## Lint and unit

- `commands.lint`: exit 0 (shellcheck present).
- `commands.unit`: 160 ran, OK, 63 skipped (discord.py missing; Tooling gaps).

## Bot reconciliation

- REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

- Not run: `commands.preview` is empty and the change has no browser UI (Discord text only).

## Non-blocking notes

- `bot/run.py:562`: summarize runs drive-end's `lock.sh status` through `subprocess.run` with no timeout (`scripts/drive-end.py:82`). The worker thread keeps the event loop free, but `request_loop` awaits it. A `lock.sh` stuck on its mutex would stall the heartbeat and request taking for every later project, while the bot bounds its own lock reads with `LOCK_READ_TIMEOUT` (`run.py:182`). Not reproduced. A `wait_for` around the `to_thread`, or a timeout in drive-end, would bound it.
- `bot/run.py:574`: logs that stay `interrupted` are re-summarized every sweep forever. That cost grows with crash history even after finding 1 is resolved, unless the spec decision also stops reading them.
- `bot/tests/test_discord.py` `StartupTest`: `start_up` builds `NoticeRecord(run.notices_path())`, which reads the owner's real `~/.local/state/code-factory/drive-notices.json`, because `STATE_DIR` binds at import (implementer's out-of-scope finding). It is read-only today.
- `NoticeRecord.save`: `except BaseException: os.unlink(tmp)` would mask the original error if the unlink failed. This is the same shape as `write_alive` (`run.py:150-157`), so it is fine by convention.

## Coverage

- Files reviewed in full:
  - `bot/run.py` (the diff and `request_loop`, `served_projects`, `state_path`, `write_alive` context)
  - `bot/discord_transport.py`
  - `bot/fake.py`
  - `bot/tests/test_discord.py` (the diff)
  - `tests/acceptance/test_drive_end_sweep.py`
  - `docs/guide.md` (the diff)
  - `scripts/drive-end.py` (`summarize` and helpers, read to trace values)
- Conventions: compared against siblings.
  - Logging: `log.exception` / `log.warning` with `%s`, as `run.py:182-190` does.
  - Atomic write: `write_alive`, `run.py:146-157`.
  - Test layout: acceptance driver-in-subprocess, as `tests/acceptance/test_take_request.py` does; table rows with `subTest`.
- REPO.md Review checklist:
  - Every diff: no REPO.md field, state-file or layout change.
  - Bot section: no new interaction handler; the new worker thread is noted above; board access is read-only through `board.py`.
  - Scripts and Engine prompts sections: not touched.
- Not run: acceptance suite and test files, per instructions. The implementer's single-file run of the new spec (18 OK) is the record relied on.

## Spec gaps

- Scope `bot/run.py` rules 1 and 2 (and the M5 design's notice record, step 2) record `interrupted` as "true exactly when the end is that value". drive-end reports an old interrupted log as `running` whenever another drive holds the project's lock, so the record flips back and the log posts `interrupted` again after every later drive. A bot restart during a drive also makes every old crashed log post once. The spec must decide how a log already posted, or recorded, as `interrupted` is treated when it later reads `running` with no new write. Options:
  - keep `interrupted: true` sticky until `ended`;
  - stop re-reading an interrupted log whose mtime has not changed;
  - have drive-end judge `running` by this log's own drive rather than any `drive-` lock of the project.
  It must also add a criterion for the case. The ticket author or designer decides, since it changes a design contract row.

## Verdict
verdict: NEEDS_SPEC
tip: 1883f12211160920510cc7f75a92b398ada030b1
