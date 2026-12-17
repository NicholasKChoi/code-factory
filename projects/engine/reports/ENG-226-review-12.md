# ENG-226 review 12

- Branch `eng-226-bot-drive-end-post`, tip 3a36308a64b40f4fe09ee0552fce3a7956fd6889, base `origin/main` (f0f3f89).
- This is a full review against the Scope and Acceptance as rewritten by Re-spec 3. The three new commits (68e71fd, 7dcf1c3, 3a36308) were read line by line on top of the 1883f12 work, which was re-read against the new rules.
- Scratch: `review-eng-226-bot-drive-end-post`. Diff: `git diff origin/main...HEAD` (6 files, +877/-20).

## Blocking findings

1. `docs/guide.md:358-360` - contract (text) - the new sentence "A drive log followed by a newer drive's log is not posted while that newer drive runs, and once the bot has read it in that time with the newer log present, it is never posted as interrupted." overstates what the code does.
   - What the code does: the superseded rule only applies to a `running` read (`bot/run.py:572`, `superseded = end.end == "running" and path != paths[-1]`). A superseded log that reads `ended` follows rule 2 unchanged, as Scope says. So an older log whose `ended` line the bot has not yet read still posts its stop or end while the newer drive runs.
   - Reproduced with `/tmp/review-ENG-226/probe12.py`, which uses the real `drive_end_sweep`, `NoticeRecord` and `FakeTransport`:
     - Sweep 1: log A is live and newest. No post.
     - Between sweeps, A writes `stopped: done` and `ended`, and drive B writes its log.
     - Sweep 2: B is running and newer, yet A posts `**P: drive stopped**: stopped: done`.
   - This is reachable in production whenever a drive starts within one sweep of the previous drive's end (for example a drive started from a shell or a script right after the last one stopped).
   - Why it matters: the guide is the owner's reference for when the bot pings them. It says no message comes for an older drive while a newer one runs, but one does. The criterion's "no statement the posting rules contradict" therefore fails.
   - Facts to keep:
     - a superseded log is silent, as far as the code makes it, while the newer drive runs;
     - once read in that time with the newer log present, it is never posted as interrupted.
   - Replacement for the sentence: "A drive log followed by a newer drive's log is not posted as paused or interrupted while that newer drive runs, and once the bot has read it in that time with the newer log present, it is never posted as interrupted."
   - Checked against the code:
     - While the newer drive holds the lock, a log with no `ended` line reads `running`. Being superseded, it posts nothing (`run.py:573`), so it is never posted as paused or interrupted.
     - The read records `interrupted: true` (`state_of`, `run.py:450`). That value stays set, so `news_for_owner` (`run.py:457`) never posts it as interrupted afterwards.
     - A post with an `ended` end reads "stopped" or "ended" (`what_happened`), never "paused" or "interrupted".

## Acceptance criteria

| # | criterion | verdict | evidence |
|---|-----------|---------|----------|
| 1 | Old logs recorded silently; a restart is silent | pass | A:249. The restart row uses a start time before the logs' mtime, so only the record keeps the run quiet. |
| 2 | Ends after the start post once, and only the right ones post | pass | A:264, rows over stop, interrupted (start time now-400 through the new parameter), yield, drain and running, across 3 sweeps. |
| 3 | Each pause posts once with its own time; pause then pass; a non-pause running log is silent | pass | A:283 |
| 4 | Interrupted then ended posts again only when it notifies; a log that stays interrupted posts once | pass | A:298 |
| 5 | A summarize failure keeps the record and retries; a new log stays out; another project still posts | pass | A:356 |
| 6 | A post failure keeps the record; the next sweep posts once | pass | A:377 |
| 7 | A failed record write posts once and logs once | pass | A:385 |
| 8 | A deleted log is dropped; an unlistable dir keeps its entries | pass | A:393 |
| 9 | Two projects, one post each, each under its own title (heading or folder) | pass | A:344 |
| 10 | List order, URLs, dedup, missing id, no thread, no empty section, overflow `k` | pass | A:439, A:464 |
| 11 | An overlong reason or title fits, keeping the mention and the title | pass | A:478 |
| 12 | Record under XDG/HOME whatever TMPDIR is; unparseable file; interrupted write | pass | A:495, A:507, A:516 |
| 13 | A raising sweep or a missing transport does not stop requests or the heartbeat | pass | A:409; `run.py:610-616` has its own `try`. |
| 14 | summarize runs off the event loop | pass | A:425; `asyncio.to_thread` at `run.py:568`. |
| 15 | start_up mapping, start time and record; a request_loop with the old arguments runs no sweep | pass | D:599-631, D:633, A:431 |
| 16 | `post_message` send arguments, `allowed_mentions`, thread URL; FakeTransport records | pass | D:176 |
| 17 | (respec 3) Interrupted then another drive: one post; superseded logs (before the start, after-start baseline) silent; the newest log's crash posts | pass | See below. |
| 18 | (respec 3) guide rows and paragraph | fail | Finding 1. |
| 19 | No INVARIANTS.md regressions | pass | See Invariants touched. |

Criterion 17 detail:
- Evidence: A:316, four rows in one bot run with the real `lock.sh` and `drive-end.py`.
- Lock timing: lock actions apply before sweep 2 or sweep 1, and the release before sweep 4.
- Records: `records["N"]` is taken at the start of sweep N, before that sweep's actions. So the control assertion A:335 (`records["4"]`, newest log `interrupted: false`) reads the state while the lock was still held.
- Traced each row by hand. Each fails under its stated break: drop the sticky term, `superseded = False`.

## Invariants touched

- **No owner answer is lost** (`bot/**`): holds.
  - The change stays inside `drive_end_sweep`, which still runs after `take_request` under its own `try/except Exception` (`run.py:610-616`).
  - Board sync, `watch`, and request taking are untouched.
- **Merging stays gated**: holds. The bot loads `drive-end.py` by path and adds no `gh` call.
- **State upgrades are never skipped**: not touched. `drive-notices.json` is per-user and its shape is unchanged; no REPO.md field changes.
- spec-checklist "Every Discord answer path writes QUESTIONS.md": no answer path changed.
- LESSONS per-user state (`bot/**`): the record stays under `STATE_DIR`; covered by A:495.

## Contract and design

- The design file `design/M5.md` already carries the Re-spec 3 edits:
  - steps 1 and 2 state the superseded rule and the sticky `interrupted`;
  - the sweep rows at lines 216-217 are present.
- The code matches them, and the `drive_end_sweep` signature and record shape are unchanged.
- Log ordering: `drive-loop.sh:204-212` names logs `drive-<YYYYmmdd-HHMMSS>[_NN].md`. `.` sorts before `_` and before digits, so a plain name sorts before its suffixed names and before the older `drive-YYYYmmdd-HHMM.md` form's successors. `driver-handoff.md` does not match `drive-*.md`. The name order used for "superseded" is start order.
- Doc claims (implementer report 11):
  - The module docstring sentence holds.
  - The `drive_end_sweep` docstring sentences hold.
  - The guide sentence "It stays silent when …" holds against `owner_needed` (`scripts/drive-end.py:144-151`).
  - The guide sentence "A drive log followed by …" fails (finding 1).

## Mutation record check

- `mutation-items.sh` over `origin/main..HEAD` gives `at 3a36308a… 53e76f5f6c8a0203`. That is the same hash as the newest implementer report (11). No acceptance-test report exists for this ticket.
- Every printed item has a row whose failing `file:line` is its own assertion: the A items, the D items, every table row, and a claim row for each claim in each test name.
- The new test's name has two claims, "another drive's lock never reposts a crash" and "a superseded log never posts one". Each has a row naming the rejected alternative, and each failing line is A:340 in the right subTest.

## Pre-existing tests edited

- No pre-existing test was edited in this pass. The earlier `StartupTest` edits are allowed by the ticket's rule for tests that pin the `start_up` call shape (checked in review 8).

## Lint and unit

- `commands.lint`: exit 0. shellcheck is present; allow-coverage, load-budget and migration-check pass.
- `commands.unit`: 160 ran, OK, 63 skipped (discord.py is missing; REPO.md Tooling gaps names it).

## Bot reconciliation

- REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

- Not run: `commands.preview` is empty, and the change has no browser UI (only Discord text).

## Non-blocking notes

- `bot/run.py:450` (`state_of`): a log that reads `ended` after a sticky `interrupted` is recorded `{"ended": true, "interrupted": true}`. The design says `interrupted` stays true "until the log reads `ended`". An ended log is never read again, so the leftover `true` has no effect.
- `bot/run.py:568`: crashed logs recorded `interrupted: true` are summarized every sweep forever, and each one runs a `lock.sh status` with no timeout (`scripts/drive-end.py:82`). This carries over from review 8 and is unchanged. A stuck `lock.sh` would stall `request_loop` (the heartbeat and request taking) for every later project. Not reproduced.
- `tests/acceptance/test_drive_end_sweep.py:54`: `import subprocess` is placed inside `lock()` in the driver rather than in the driver's top import line. This is cosmetic.
- Re-spec 3's own guide wording ("not posted as interrupted unless the bot read it interrupted before the newer drive started") is also not exact. A newer drive that starts, writes its log and ends within one sweep can leave an older crashed log that is read `interrupted` only after that drive ends. That log then posts once. This is a narrow case and the guide does not use that wording.
- The `StartupTest` read of the owner's real `drive-notices.json` (the implementer's out-of-scope finding) still stands. It only reads.

## Coverage

- Read in full at the tip:
  - `bot/run.py` (the diff, plus `request_loop`, `start_up` and `main` `start_board`)
  - `bot/discord_transport.py` (the diff)
  - `bot/fake.py` (the diff)
  - `bot/tests/test_discord.py` (the diff)
  - `tests/acceptance/test_drive_end_sweep.py` (whole file)
  - `docs/guide.md` (the diff)
- Read to trace values:
  - `scripts/drive-end.py` (`live_drive_lock`, `end_of`, `classify`, `owner_needed`)
  - `scripts/drive-loop.sh` (log naming, lock order)
- Conventions: the new test follows the file's table-with-`subTest` style and the driver's action table, and it reuses `run.LOCK`. Logging is unchanged.
- REPO.md Review checklist:
  - Every diff: no REPO.md field, state file or layout change.
  - Bot section: no new handler; no new background task; board access is read-only.
  - Scripts and Engine prompts sections: not touched.
- Not run: test files and the acceptance suite, per the review instructions. The implementer's single-file run (19 OK) is the record relied on.

## Required fixes

- [ ] docs/guide.md:358 - (text) replace the sentence "A drive log followed by a newer drive's log is not posted while that newer drive runs, and once the bot has read it in that time with the newer log present, it is never posted as interrupted." with "A drive log followed by a newer drive's log is not posted as paused or interrupted while that newer drive runs, and once the bot has read it in that time with the newer log present, it is never posted as interrupted."

## Verdict
verdict: REQUEST_CHANGES
tip: 3a36308a64b40f4fe09ee0552fce3a7956fd6889
text-only: yes
