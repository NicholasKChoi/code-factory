# ENG-331: Log every recorded answer and report acceptance rates per item class

- **Type**: Feature
- **Component**: bot
- **Milestone**: M8
- **Priority**: high
- **Risk**: high
- **Invariants**: No owner answer is lost (`bot/**`); Rules agree across agents (`agents/retro.md`); Merging stays gated (`scripts/answers.py`, `scripts/answer-log.py` add no PR step); Plugin paths stay portable (`agents/retro.md` names the script as `${CLAUDE_PLUGIN_ROOT}/scripts/answer-log.py`)
- **Unverified assumptions**: none
- **LOC estimate**: 310 (`bot/board.py` record_answer, `update` restructure, item_class, pick/recommendation parsing ~120; `scripts/answer-log.py` rate and propose ~120; `bot/sync.py`, `scripts/answers.py`, `scripts/retro-gather.py` ~20; `agents/retro.md` prose)
- **Depends on**: ENG-332, ENG-330
- **On merge**: none
- **Source**: M8.2; design/M8.md C3, C4, Behavior rules "answer log"

## Context

Nothing records what the owner answered or whether it matched the recommendation, so the retro cannot say which item classes are safe to auto-answer (M8.3). Every answer must go through one write, `record_answer`, that appends a line to `answer-log.jsonl` under the same board lock that writes the answer, without ever losing the answer itself.

## Scope

`bot/board.py`:
- Add `CLASSES`, `AUTO_CLASSES`, `LOG_NAME`, and `item_class(item)` with the values and precedence of design C3.
- Add `record_answer(path, qid, text, source, thread=None, now=None) -> "set" | "unchanged" | "gone"`, where `path` is the QUESTIONS.md path. In one hold of the board lock it reads the board, calls `set_answer`, writes the board, and on `set` appends one JSON line (design C4 keys, in that order) to `LOG_NAME` beside the board before the lock is released. `locked` is not re-entrant (each call opens a new fd and `flock`s it, so a nested call in one process blocks), and `update` writes the board only after `fn` returns, so `record_answer` cannot nest `update` in `locked` nor append from inside `fn`: restructure `update` so the read-apply-promote-write sequence can be followed by a step that runs after the write under the same hold (the helper's shape is the implementer's). Every existing `update` caller (the `board.py` CLI verbs, `sync.py`, `answers.py`, the tests) keeps its behavior and its tests their assertions. The line is appended only after the board write succeeded: when the write raises (the temp-file write, `chmod`, or `os.replace`), no line is appended and the error propagates as `update` propagates it today. A failed append (log is a directory, not writable) prints one line to stderr and leaves the recorded answer; no retry. A missing log is created on the first append. `unchanged` and `gone` append nothing.
- The line's `class` is `item_class` of the item as answered; `kind`, `picked`, `recommended`, `matched`, `at` (the `answered` field's time) and `source` follow C4. `recommended` is the first letter of `recommendation:` when it is an option's letter, else `null` (C4). `picked` uses the same test as `answers.label` (the answer is exactly an option's letter, `<letter>)`, or `<letter>) <text>`); `scripts/answers.py` imports `bot/`, so the test must live where `board.py` can reach it without a circular import, and `answers.label` and `sync.options` keep their results for every input they handle today.
- `board.py answer` CLI calls `record_answer` with its `<source>` argument. Update the `board.py` header usage to say the answer is also logged.

`bot/sync.py` `Sync.handle`: call `record_answer` (source `discord`) in place of `board.update(... set_answer ...)`, keeping the `async with self.lock` section, the `set`/`unchanged`/`gone` replies, and `on_answer`. After this, no production code calls `set_answer` except `record_answer` (grep `set_answer` over `bot/`, `scripts/`; tests keep calling it directly).

`scripts/answers.py` `commit`: add the project's `answer-log.jsonl` (`board.LOG_NAME`, when it exists) to the paths it adds and commits, beside QUESTIONS.md; when it is absent the commit runs as today. Existing `tests/acceptance/test_answers.py` cases keep their assertions (they write answers with `set_answer` directly, so no log exists there).

`scripts/answer-log.py` (new, header states the contract):
- `rate <PROJECT_DIR> [--since <YYYY-MM-DD>]`: Markdown table `class | answered | matched | rate | auto | free-form`, one row per class in `CLASSES` order, only classes with an entry. Only the last entry per `id` counts. `auto`-source entries count in the `auto` column and are left out of `answered`, `matched`, and `rate`. `rate` is `matched/answered` as a whole percentage rounded down (floor of `matched*100/answered`, so a shown rate never exceeds the exact one), `-` when `answered` is 0. `free-form` counts counted entries with `picked: null`. `--since` keeps entries whose `at` date is on or after it. A missing log prints `No answers logged.`. Exit 0; 1 on a malformed line (line number on stderr); 2 on usage.
- `propose <PROJECT_DIR> [--since <YYYY-MM-DD>]`: prints, one per line and in `CLASSES` order, each class in `AUTO_CLASSES` whose exact rate is at least 90% (`matched*100 >= 90*answered`, integer arithmetic, with `answered` and `matched` as in `rate`) and whose `answered` is at least 10. The design's approved rule is "90% or more", so a rate just under 90% that would round to 90 is not proposed; floor display keeps the `rate` column consistent with it. Same exits as `rate`. This puts the retro's opt-in threshold in code a test runs; the retro prose only calls it.

`scripts/retro-gather.py`: add source `answers` (file `answers.md`) after `cost` in `SOURCES` and `COLLECTORS`: stdout of `answer-log.py rate <PROJECT_DIR>` with `--since <since-date>` when set. Like `cost`, it reads the working tree, not the pin; update the header's source list and that note. Update the `source ... ok` stdout pins in `tests/acceptance/models/retro-gather.json` and the tests that enumerate sources (`test_retro_gather.py`, `test_retro_gather_model.py`; examples: the source-name loops and the manifest assertions).

`agents/retro.md`: add Source 8 (`answers.md`) and the class table to the Metrics section; the opt-in proposal comes from running `answer-log.py propose` (not opted in = the class has no `autoAccept` window in REPO.md, and a repo without the field has none), with a class proposed for opting in only when that call lists it. Keep `allow.py` coverage of the new script call (`test_allow_coverage.py`).

Docs and comments made untrue (searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `bot/`, `scripts/`): the `board.py` and `sync.py` header comments saying answers go "through board.set_answer" (`bot/sync.py` module docstring); the `scripts/answers.py` header sentence listing the files it commits (BACKLOG.md, MILESTONES.md, QUESTIONS.md); the `retro-gather.py` header source list and cost-only working-tree note; `agents/retro.md` source list and Metrics; `references/manage/questions.md` "Chat answers" (`$B answer <id> chat`) needs no edit, the CLI keeps its arguments.

**Out of scope:** auto-accept (`Sync.autoaccept`, source `auto` writers), the `digest` and `auto` board fields (so `item_class` reads `digest` with `fields.get`, which is absent today), any migration or template change (the log is created on first append and nothing existing reads it), and changing how `answers.py` applies answers.

## Diagrams

```mermaid
flowchart LR
  Tap[Discord tap or reply] --> H[Sync.handle] --> RA[board.record_answer]
  CLI[board.py answer, source chat/terminal] --> RA
  RA -->|set_answer + write, under board lock| Q[QUESTIONS.md]
  RA -->|append after write, same lock| L[answer-log.jsonl]
  L --> R[answer-log.py rate / propose] --> RG[retro-gather answers.md] --> Retro[agents/retro.md]
```

## Acceptance criteria

- [ ] `record_answer` on an open item with a recommendation appends exactly one line to the log beside the board, with the C4 keys in order, and returns `set`; the board holds the answer. A test per `matched` case: picked equals recommended (`true`), picked differs (`false`), free-form reply with a recommendation (`picked` null, `matched` false), no recommendation (`recommended` and `matched` null), and (respec 1) a recommendation whose first letter is not an option's letter (`recommended` and `matched` null).
- [ ] `record_answer` returning `unchanged` (same text again) or `gone` (deleted item, or a thread mismatch) writes no line and creates no log file. A re-answer with different text appends a second line.
- [ ] (respec 1) When the board write raises during `record_answer` (for example `os.replace` fails), no log line is written, no log file is created, and the error propagates to the caller; a test fails if the line is appended before the write or the error is swallowed.
- [ ] (respec 1) Concurrent `record_answer` calls from separate processes on distinct open items leave every answer on the board and exactly one log line per call, each a complete JSON object; and a test fails if the line is appended after the board lock is released (the implementer chooses how the test observes the lock during the append).
- [ ] With the log path a directory, `record_answer` still returns `set`, the board holds the answer, and one stderr line is printed; a test fails if the append error propagates or the answer is rolled back.
- [ ] The line's `class` and `kind` follow the rule for each of: a `backlog` item, a `blocks: backlog` item, a `criterion` item, each of the four kinds, and an item with no or an unknown kind (`decision`); a test fails if `triage` does not beat `check`, or `check` does not beat `kind`.
- [ ] A reply sent through `Sync.handle` lands in the log with source `discord`, and `board.py answer <id> chat` lands with source `chat`; neither path writes the answer without the line on `set`.
- [ ] `answer-log.py rate` on a fixture log prints one row per class present, in `CLASSES` order; only the last entry per `id` counts; `auto` entries appear only in the `auto` column; `free-form` counts null picks; `rate` is `-` for a class whose only entries are `auto`; (respec 1) a class whose exact rate is just under 90% but rounds to 90 shows a rate below 90 (a test fails if the rate is rounded instead of floored); `--since` drops older entries; a missing log prints `No answers logged.` (exit 0); a malformed line exits 1 naming its line number; bad arguments exit 2.
- [ ] `answer-log.py propose` lists a class in `AUTO_CLASSES` at the rate 90 and answered 10 boundary (included), one answer fewer or one point lower (excluded), a class outside `AUTO_CLASSES` with a perfect rate (excluded), and counts only the last entry per `id` and no `auto` entries; (respec 1) a class with at least 10 answered whose exact rate is just under 90% but rounds to 90 is not listed (a test fails if `propose` compares a rounded rate).
- [ ] (respec 1) `answers.py` applying an answer commits `answer-log.jsonl` with QUESTIONS.md when the log exists (the state clone's status is clean afterwards and the commit lists the log), and commits without error when it is absent; a test fails if the log is left out of the commit.
- [ ] `retro-gather.py gather` writes `answers.md` with the `rate` output for the window and lists `source answers ok answers.md` after `source cost`; a failing `answer-log.py` gives `source answers failed ...` while the other sources still complete. `models/retro-gather.json` and every test enumerating sources pass with the new source.
- [ ] `agents/retro.md` Metrics includes the per-class table and names `propose` as the only way an opt-in is proposed (review reads it against `answer-log.py`).
- [ ] After the change no production code outside `board.record_answer` calls `board.set_answer` (a test over the bot's `Sync.handle` path proves the log line appears, so a leftover direct call fails it).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2027-01-01

- Underspecified: the order "board write, then append, under one lock hold" had no test (no board-write-failure or concurrency/lock case), `update` cannot be nested in `locked`, the `rate` rounding and `propose` threshold comparison were unstated, the non-option `recommended` letter had no case, and the `answers.commit` change had no criterion.
- Changed: Scope restructures `update` for a post-write step in the same hold, fixes floor display and exact `matched*100 >= 90*answered` comparison, and states the commit rule; criteria added for write failure, concurrent writers with lock hold, `answers.commit`, the rounding boundary in `rate` and `propose`, and the non-option recommendation.
- No branch exists; no prior work stands.
