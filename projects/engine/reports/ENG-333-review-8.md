# ENG-333 review 8

- Branch `eng-333-drive-notices-digest`, tip `15580f8a4486f86b0a59674b439a918f5d490aab`. This is a first review against `origin/main` (880eafd5), not a delta review.
- Scratch checkout: `worktrees/review-eng-333-drive-notices-digest`.
- Files changed: `bot/run.py`, `bot/tests/test_discord.py`, `docs/guide.md`, `tests/acceptance/test_drive_end_sweep.py`.

## Blocking findings

- docs/guide.md:374 - contract (text)
  - What: the new window table heads its value column `Default`. In this guide a `Default` column means a value a setting can change (the Settings table at docs/guide.md:389). These windows are fixed module constants, `DIGEST_QUIET = 900` and `DIGEST_HOLD = 3600` in bot/run.py:456-457. The ticket puts a setting for them out of scope ("the constants are fixed").
  - Why it matters: the doc claims more than the code does. An owner reading it will look for a setting that does not exist.
  - Direction: replace the line `  | Window | Default | What it does |` with `  | Window | Length | What it does |`.
  - Facts to keep: two windows, `quiet` 15 minutes and `hold` 60 minutes, and both "What it does" cells word for word. Only the column name changes.

## Acceptance criteria

1. Pass. An urgent End posts in its own sweep, and its held entry is dropped and saved before the post (bot/run.py:696-700).
   - `test_an_urgent_end_stopped_at_its_drop_write_leaves_the_held_entry_for_one_digest_post`: a stop at the drop write leaves the entry pending. The urgent path does not post, because the restart's `started` is later than the log's mtime. The digest posts it once.
   - `test_an_urgent_end_stopped_after_its_post_leaves_no_entry_for_a_digest`: no entry is pending and no digest post follows. The journal is compared as a set, which accepts the re-post of the urgent notice (the accepted window).
   - A post-before-drop mutation fails S:689.
2. Pass. A failed urgent post `continue`s before `record.set` (bot/run.py:701-703), after the drop. `test_a_failed_urgent_post_drops_the_entry_keeps_the_record_and_posts_once_next_sweep` checks that the pending file is empty afterwards, the record is unchanged, and the only post is the urgent one in sweep 3.
3. Pass. A held End calls `digest.add`, which saves, before `record.set` (bot/run.py:693, 705). `test_a_held_end_stopped_at_its_record_write_posts_once_after_the_restart` covers it.
4. Pass. `add` assigns to `self.logs[path]`, so there is one entry per path, and it sets `first` only when the digest is empty (bot/run.py:508-515). `test_a_later_end_replaces_its_entry_and_first_stays_until_the_digest_empties` covers it.
5. Pass. `due` checks `now - last >= 900 or now - first >= 3600` (bot/run.py:532); the operators and timestamps are correct. The test's table rows sit exactly on 900 and 3600 and one second below each.
6. Pass. A single entry goes through `drive_notice` (bot/run.py:737-740). The test compares it with a live no-digest run.
7. Pass. The digest posts one mention, the drive lines in dict order, and one list deduped by `(project, item.id)`, prefixed only when it spans several projects (bot/run.py:741-754). The test has one-project and two-project rows.
8. Pass. Boards are read in `digest_notice` at flush time. The test answers Q5 between the hold and the flush.
9. Pass. The waiting stage is cut before the drive stage, and the fallback fits TEXT_MAX: a drive line is at most budget - 64 characters, and the three "…and" lines take at most about 55. The test has both stages as rows.
10. Pass. A failed post returns before `remove` (bot/run.py:780-784). `remove` uses an identity check, so an entry replaced or added during the post stays. Both have tests.
11. Pass. There is one `flush_digest` call after the project loop, guarded by `record is not None and digest is not None` (bot/run.py:820-824), and `due` needs a non-empty digest. The test has digest, no-digest, and no-record rows.
12. Pass. `start_up` passes `DriveDigest(digest_path())` (bot/run.py:851), and `test_discord.py:710-711` asserts it. The restart rows in `test_a_restart_flushes_the_stored_digest_by_its_stored_first_and_last` cover the restart.
13. Pass. `load` follows `NoticeRecord.load` and logs one warning. The table test has rows for a missing file, a file that is not JSON, a wrong entry, and an extra key.
14. Pass. `held_board` falls back to `<project>/QUESTIONS.md`, and `read_board` tolerates a missing file. `board_title` falls back to the folder name. `test_a_deleted_log_and_an_unserved_project_still_post` covers this.
15. Pass. The record is set for the held path, so a later sweep skips the log or finds no news. Every post-count assertion runs sweeps after the post (for example, the quiet row posts `[3]` over 4 sweeps).
16. Pass.
    - I ran `python3 -m unittest discover -s bot/tests` in the scratch: 162 tests, OK.
    - Per the rules, I did not run `test_drive_end_sweep.py`. The implementer's record shows 39 tests OK, plus reruns.
    - No pre-existing assertion changed. The DRIVER passes `digest=None` unless `cfg["digest"]` is set, and it passes `record` unless `no_record` is set.
17. Fail, on docs/guide.md:374 only (the blocking finding above).
    - The guide names the at-once cases and the held cases, and these match `urgent` and `drive_end.owner_needed`.
    - The module docstring and the `drive_end_sweep`, `request_loop`, and `start_up` docstrings describe both paths and name `drive-digest.json`. I checked each sentence in the implementer's Doc claims list against the code.
18. Pass. See Invariants below.

## Invariants and checklist

- **No owner answer is lost** (`bot/**`): holds. The notice path only reads boards (`boardlib.parse`) and writes no answer. Spec-checklist item "Every Discord answer path writes QUESTIONS.md": no answer path is touched.
- **State that two processes must agree on lives under the per-user state dir** (LESSONS, `bot/**`): holds. `digest_path` mirrors `notices_path` under `STATE_DIR`.
- **State upgrades are never skipped**: not touched. The pending file is a per-user file outside the state dir. No REPO.md field or state-dir file changed.
- **Key surfaces / Out of scope / open questions**: no Key surface changed. No setting for the windows was added. The constants 900 and 3600 are the design's Defaults. No open question was answered with an invented constant.
- **Input validation**: the pending file is nested and checked by hand (`valid_held`/`valid_digest`). The PROJECT.md 2026-11-23 stdlib-only decision and the `NoticeRecord` precedent cover this.
- **Existing-tests rule**: the `test_discord.py` edit only adds two assertions, which the ticket allows. `test_drive_end_sweep.py` has no pre-existing case edited.
- **Mutation record**: `mutation-items.py check <task checkout> origin/main ENG-333-implementer-7.md` exited 0 and printed nothing. No earlier acceptance-test report exists, so there was no `--skip-hash`.
  - I read the claim rows for all 16 new test names; each claim has a row whose failing line checks it.
  - Each failing `file:line` is its item's own assertion (spot-checked S:689, S:700, S:704, S:728, S:771, S:781, S:807, S:844, S:879, S:883, S:908, S:931).
- **Lint**: `commands.lint` was run in the scratch and exited 0: py_compile, `test_allow_coverage` (20 OK), `test_load_budget` (9 OK), and `migration-check.py`.
- **Review bot**: REPO.md has no `reviewBot` block; section skipped.
- **UI inspection**: not run. `commands.preview` is empty, and the change has no browser UI.

## Bot reconciliation

None. No review bot is configured.

## Non-blocking notes

- bot/run.py:527-528: after a partial flush, `remove` sets `first = since`. Strictly, the ticket says "`first` stays until the digest empties." This branch is not reachable in production. `request_loop` awaits `flush_digest` in order, and nothing else calls `digest.add`, so no entry can join during a post; only the test's `add_during_post` hook reaches it. The implementer's report notes this caveat.
- bot/run.py:475: `valid_digest` accepts `NaN`/`Infinity` for `first`/`last`, since `json.load` parses them. `due` would then never fire for that digest. Only a hand-edited file can produce this.
- The implementer reported one uncaptured `DigestRestartTest` failure that did not reproduce in 36 reruns. I read the class for timing dependencies. The mtime-versus-`started` choices have at least 1 s of margin (`time.time() + 1`, `time.time() - 60`), and the pause logs are read well inside drive-end's 120 s interrupted threshold. I found no cause. Acceptance-test (Risk high) and CI will run it again.

## Coverage

- **Files reviewed in full**: the `bot/run.py` diff with surrounding context (`NoticeRecord`, `news_for_owner`, `notice_head`, `served_projects`, `board_of`, `start_board`), the `bot/tests/test_discord.py` diff, the `docs/guide.md` diff against the guide's Drives and Settings sections, and the `tests/acceptance/test_drive_end_sweep.py` diff, including the DRIVER and `run_bot`.
- **Also read**: `scripts/drive-end.py` (`owner_needed`, the class list) and `bot/discord_transport.py` `thread_url`. All transports share one channel and guild, so posting through the first served transport gives correct thread URLs.
- **Conventions**:
  - `DriveDigest.load`/`save` and `digest_path` match `NoticeRecord` (bot/run.py:393, 412-453).
  - `valid_held` matches `valid_entry` (bot/run.py:397).
  - The tests follow the SweepCase/subTest table style of the file's existing classes.
- **REPO.md Review checklist**: I applied the Every diff steps and the Bot section. No interaction handler, background task, or board edit was added.
- **Not reviewed**: acceptance runs, which are not this gate's to run.

## Required fixes

- [ ] docs/guide.md:374 - (text) Replace `  | Window | Default | What it does |` with `  | Window | Length | What it does |`. Keep the `quiet` 15 minutes and `hold` 60 minutes rows and their "What it does" text unchanged.

## Verdict
verdict: REQUEST_CHANGES
tip: 15580f8a4486f86b0a59674b439a918f5d490aab
text-only: yes
