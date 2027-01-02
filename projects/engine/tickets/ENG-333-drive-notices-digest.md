# ENG-333: Batch quiet drive-end notices into one digest message

- **Type**: Feature
- **Component**: bot
- **Milestone**: M8
- **Priority**: medium
- **Risk**: high
- **Invariants**: No owner answer is lost (Paths `bot/**`; the notice path touches no answer write, and a notice must never be lost or posted twice across a restart, apart from the accepted windows Scope names)
- **Unverified assumptions**: a transport `post_message` that raises means nothing was delivered (the tests' `FakeTransport` raises before recording; a real Discord call that times out after delivery would post the digest twice, which the retry accepts); `XDG_STATE_HOME` or `~/.local/state` is writable by the bot user (an unwritable pending file is kept in memory, as `NoticeRecord` does)
- **LOC estimate**: 340 (`bot/run.py`: `DriveDigest` load/save/add/drop/remove, `drive_end_sweep` split and its drop-post-record order, `flush_digest` and its text builder, the board-path rule for an entry, `request_loop`/`start_up` wiring; about 250 of it business logic, the rest in the wiring and the notice text helpers it reuses)
- **Depends on**: none
- **On merge**: none
- **Source**: M8.5; design `design/M8.md` drive digest rows, Layouts (`drive-digest.json`), Defaults (drive digest)

## Context

`bot/run.py` `drive_end_sweep` posts one channel message per notice-worthy drive log, so several drives
ending close together ping the owner several times, and the same `Waiting on you:` items repeat in each
message. Quiet news (a normal end with items waiting, a usage-limit pause) should be held and posted as one
message after 15 quiet minutes or at most 60; a stop, a cap, or an interrupted drive still posts at once.

## Scope

All in `bot/run.py` unless noted.

- **`DriveDigest`** (new class beside `NoticeRecord`), persisted at `drive-digest.json` in `STATE_DIR`
  (next to `notices_path()`, with its own path function, so `XDG_STATE_HOME` moves both). Layout is the
  design's: `{first, last, logs: {<abs log path>: {project, end, cls, reason, passes, cost, new, pauses}}}`,
  `first`/`last` wall-clock epoch seconds; no other key is added. Load and save follow `NoticeRecord`: a
  missing file is empty; an unreadable file or one not in this layout is empty with one `log.warning`; save
  is atomic (temp file and replace) and a failed write is logged once and leaves the change in memory.
  Operations: add an entry under its log path (replaces an older entry for that path; `last` = now; `first`
  = now when the digest was empty), drop the entry for a path, and remove exactly the entries that were
  posted (an entry added or replaced during a post is not removed). The clock is injectable so tests control
  it.
- **`drive_end_sweep`** takes the digest as a further argument, `None` by default. Unchanged: which logs are
  read, `quiet`, `superseded`, `news_for_owner`, and per-log failure isolation.
  - **No digest** (`None`): every noticeable End posts at once through `drive_notice` and the record is set
    after the post, exactly as at the base. No pending file is read or written.
  - **Urgent End** (digest given; `end` `interrupted`, or `ended` with `cls` `stop` or `cap`), in this
    order: (1) when the digest holds an entry for the log path, drop it and save the pending file; (2) post
    through `drive_notice` as today; (3) set the record entry. A failed post leaves the record entry as it
    was (the next sweep posts the urgent notice, and no digest posts the log). Because the drop is saved
    before the post, a bot stopped after the post can never have the same log posted again by a later
    digest.
  - **Any other End with news** (digest given): its entry is added and the pending file saved **before** the
    record entry is set, and nothing posts in this sweep. A failed pending write is kept in memory and does
    not make the sweep post.
- **`flush_digest`** (new, async), called from `request_loop` once after each full sweep of the served
  projects (not per project), only when the loop has both a record and a digest. It posts when the digest is
  non-empty and either `now - last >= DIGEST_QUIET` (900) or `now - first >= DIGEST_HOLD` (3600); both are
  module constants. It posts one message through the transport of the first served project that has one
  (none: nothing posts and the pending file stays), with the owner mention once: a line per drive in pending
  order (title, what happened, reason, passes and cost, as the first line of today's notice carries them),
  then one `Waiting on you:` list. The list is the union of each entry's `waiting_lines`, read from the
  entry's board at flush time (so an item answered since is shown as answered), deduped by (project, Q id),
  each line prefixed by the project title when the entries span more than one project. A digest of one
  entry posts exactly the text `drive_notice` gives today for that End. Over `TEXT_MAX`: waiting lines are
  cut first (`…and <k> more`), then drive lines (`…and <k> more drives`); the result never exceeds
  `TEXT_MAX` with the mention. After a successful post the posted entries are removed and the file saved; a
  failed post keeps the pending file and the next sweep retries.
- **An entry's board**: for an entry whose `project` is served, `board_of(boards, project)`; for any other
  entry, `<project>/QUESTIONS.md` (the name the drive-end script's `open_count` already derives). When that
  file is absent or unreadable, the entry contributes no waiting lines, its title falls back to the project
  folder name (as `board_title` does for an empty preamble), and its drive line still posts. An entry whose
  log file was deleted is kept and posted the same way.
- **Accepted duplicate windows** (the ticket does not close them): the bot stopped between an urgent post
  and its record write posts that notice again, as the base does; the bot stopped between a successful
  digest post and the pending-file save posts those entries once more; a pending-file save that fails during
  the urgent drop, followed by a stop, lets a later digest post the log again.
- **Wiring**: `request_loop` gains an optional `digest` argument beside `record`, passed to each
  `drive_end_sweep`; a loop given no digest behaves exactly as at the base, and a loop given no record runs
  no sweep and no flush. `start_up` builds `DriveDigest` on load and passes it, so a restart flushes by the
  same wall clock.
- **Existing tests**: a pre-existing test that passes no digest (every case in
  `tests/acceptance/test_drive_end_sweep.py` at the base, whose driver calls `request_loop` with a record and
  no digest) keeps its assertions unchanged. `bot/tests/test_discord.py`
  `test_heartbeat_first_boot_drives_before_the_request_loop` reads the keyword arguments `start_up` passes
  to `request_loop` without pinning the full set; it keeps its assertions and gains one for the digest. The
  implementer lists every test edited.
- **Tests**: extend `tests/acceptance/test_drive_end_sweep.py`: the driver gets an injectable clock, an
  optional digest it passes to `request_loop`, reports the pending file, and can stop the bot at a chosen
  file write the way `die_on_record_replace` does (the driver exits with `os._exit` at the `os.replace` onto
  the per-user pending file or notice record, both state files outside the repo), so a restart is a second driver run over the same state dir.
  (respec 3) It also gains table cases through the driver's digest run with a clock that never reaches
  `DIGEST_QUIET` or `DIGEST_HOLD`: one log whose drive ended at the pass cap (`ended`, class `cap`), and one
  old log with no `ended` line and no drive lock (`interrupted`). Each case first holds a pause entry for
  the same log, then sweeps.
- **Docs**, each statement the change makes untrue (the implementer writes the text against the code):
  - `docs/guide.md`, the drive bullet "Messages you when it stops ... or ends with items waiting on you":
    every such event no longer messages at once. Say which cases message at once and that the rest join one
    message after a quiet window, with the window rules in the guide's format for settings (no measured
    timings).
  - The `bot/run.py` module docstring ("posts one channel message mentioning the owner when a drive
    stopped, paused, was interrupted, or ended with new items", and the state-file sentence naming only
    the notice record), and the `drive_end_sweep` and `request_loop` docstrings, which state that a sweep
    posts per log.

**Out of scope:** the drive-end record (`NoticeRecord`) format and its drop rules; `drive_notice`'s text for a
single End; `news_for_owner`; any message that is not a drive-end notice; per-project digests or a setting for
the windows (the constants are fixed); dedupe of an urgent notice's waiting lines against a pending digest;
closing the accepted duplicate windows above.

## Diagrams

```mermaid
flowchart TD
  subgraph read
    L[drive logs] --> S[drive_end_sweep: summarize, news_for_owner]
  end
  subgraph act
    S -->|interrupted / stop / cap| D[1. drop pending entry, save drive-digest.json]
    D --> P[2. post at once]
    S -->|other news| H[add pending entry, save drive-digest.json]
    F[flush_digest after the full sweep] -->|quiet 900 s or hold 3600 s| M[one message, first served transport]
  end
  subgraph record
    P -->|posted| R[3. NoticeRecord entry set]
    P -->|failed| U[record unchanged, next sweep posts]
    H --> R
    M -->|posted| C[remove posted entries, save]
    M -->|failed| K[keep pending, retry next sweep]
  end
  H -.-> F
```

## Acceptance criteria

- [ ] (respec 2) An End that is `interrupted`, or `ended` with class `stop` or `cap`, posts one message in its own sweep, and an entry held earlier for the same log is gone from the pending file afterwards. Across a stop and a restart the log's notice is never posted both by the urgent path and again by a digest. Two tests, each stopping the bot with the driver's file-write exit and restarting it over the same state dir:
  - Stopped at the write that drops the pending entry, before the write takes effect: after the restart the entry is still pending, the urgent path does not post the log (its file is not newer than the restart's start), and the restart's digest flush posts it exactly once.
  - Stopped after the urgent post and before the notice record write: the pending file holds no entry for the log and no digest posts it.

  The first test fails if the post comes before the drop is saved. (A restart re-posting the urgent notice itself after the second stop is the accepted window in Scope.)
- [ ] (respec 3) In a run whose clock never reaches `DIGEST_QUIET` or `DIGEST_HOLD`, a pass-cap drive and an interrupted drive, each with a held pause entry for the same log, post one message in their own sweep (stop-class and interrupted headings as the base gives them) and the pending file no longer holds that log. A test fails if either the `interrupted` or the `cap` class is dropped from the urgent set, so the notice would wait in the digest.
- [ ] (respec 1) When the urgent post fails, the held entry is still gone from the pending file, the record entry is unchanged, the next sweep posts the urgent notice once, and no digest flush ever posts that log.
- [ ] (respec 1) Any other End with news posts nothing in its sweep, and the pending file holds its entry. A test stops the bot at the notice record's write in that sweep and restarts it: the entry is still pending and the log posts exactly once after the restart, not never and not twice.
- [ ] A later End for an already-pending log replaces its entry (one entry per log path); `last` moves to the current time and `first` stays until the digest empties. A test fails if a second entry is appended.
- [ ] With an injected clock: nothing posts before `DIGEST_QUIET` (900 s) since the last add, one message posts at 900 s; when adds keep coming under 900 s apart, the flush happens at `DIGEST_HOLD` (3600 s) since the first add and not earlier. A test fails if either window is measured from the wrong timestamp.
- [ ] A digest of one entry posts text equal to what the base posts for that End, including the waiting lines and the single owner mention.
- [ ] A digest of several entries posts one message with one owner mention, the drive lines in pending order, and one `Waiting on you:` list; a Q id listed as new by two drives of one project appears once, and the same Q id in two different projects appears twice. The list lines carry the project title prefix when the digest spans more than one project and none when it spans one.
- [ ] Waiting lines are read from the boards at flush time: an item answered after the End is shown as answered, not as it was when held.
- [ ] A digest whose text exceeds `TEXT_MAX` posts at most `TEXT_MAX` characters with the mention kept; waiting lines are cut first with an `…and <k> more` line, and drive lines are cut (with `…and <k> more drives`) only when the waiting lines are already all cut. A test covers both stages.
- [ ] When the post fails, the pending file is unchanged, the same entries post once on the next sweep that succeeds, and the file is empty afterwards. An entry added while the flush was posting is still pending afterwards.
- [ ] The flush check runs once per full sweep of the served projects, not once per project, and never posts an empty digest.
- [ ] (respec 1) A restart with a pending file loads it and flushes it by the wall clock from the stored `first` and `last`; `start_up` passes `request_loop` a digest loaded from the pending file's path.
- [ ] A missing pending file is empty; an unreadable file or one not in the layout is empty with one logged warning and no crash, and the next add replaces it.
- [ ] (respec 1) An entry whose drive log has been deleted is still posted, with its board lines read at flush. An entry whose project is no longer served is still posted through the first served project's transport, with its waiting lines read from `<project>/QUESTIONS.md`; when that file is absent, its drive line still posts under the project folder name and it adds no waiting lines.
- [ ] A posted digest's logs are not posted again on later sweeps (the record already holds them).
- [ ] (respec 1) `python3 -m unittest discover -s bot/tests` and `tests/acceptance/test_drive_end_sweep.py` pass, and every pre-existing test that passes no digest keeps its assertions unchanged.
- [ ] (respec 1) `docs/guide.md` no longer says every ended drive with waiting items messages at once; it names the at-once cases (stop, cap, interrupted) and that other notices are batched into one message. The `bot/run.py` module, `drive_end_sweep`, and `request_loop` docstrings describe the held and at-once paths and name the pending file. Review reads them against the code.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2027-01-01

- Underspecified: the order of the urgent post and the pending drop; the board of an entry whose project is not served (the layout has no board path); and what a sweep given no digest does, which left the rule for existing tests a guess.
- Changed: the urgent path is fixed as drop-and-save, post, record, with stop-and-restart tests for it and for the held path (the driver exits at a chosen file write, as `die_on_record_replace` does); an unserved entry reads `<project>/QUESTIONS.md` with a stated fallback; `digest=None` keeps the base behavior and skips the flush, so pre-existing tests keep their assertions; the accepted duplicate windows and the module docstring are now in Scope.
- No branch exists yet; no work to keep.

## Re-spec 2 - 2027-01-02

- Underspecified: the first criterion said "posted exactly once across both runs" without saying what each stop point leaves behind.
- Changed: the criterion is now a rule per stop point (at the drop write the entry stays pending and the restart's digest posts it once; after the urgent post and before the record write no entry is pending and no digest posts it), with the never-both-urgent-and-digest rule; Scope is unchanged.
- No branch exists yet; no work to keep.

## Rework 1 - 2027-01-02 (review, text)
Source: reports/ENG-333-review-8.md; passed tips: none; bounced tip: 15580f8a4486f86b0a59674b439a918f5d490aab

### Required fixes
- [x] docs/guide.md:374 - (text) Replace `  | Window | Default | What it does |` with `  | Window | Length | What it does |`. Keep the `quiet` 15 minutes and `hold` 60 minutes rows and their "What it does" text unchanged.

## Re-spec 3 - 2027-01-02

- Underspecified: no test pinned the `interrupted` and `cap` urgent classes; dropping either left every test green.
- Changed: Scope's Tests line and a new criterion add the pass-cap and interrupted cases, each with a held pause entry, on a clock that never flushes.
- Branch work stands; only these test rows are added.
