# ENG-218: question-bot start must not record a wrapper that lost the bot lock

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (its `Paths:` include `scripts/**`; the change touches no PR path)
- **Unverified assumptions**: `flock -n` on an fd the wrapper inherits fails immediately while another process holds the lock, and the lock is released when the holder exits
- **LOC estimate**: 25 (`start` in scripts/question-bot.sh: a lock-held check before the record writes, plus the wrapper's lock-loss signal)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item from ENG-211 review (reports/ENG-211-review-8.md); owner triaged as standalone bug

## Context

`scripts/question-bot.sh` `start` calls `stop`, then spawns a `setsid` wrapper that runs `flock -n 7 || exit 0` on `bot.lock`. When the systemd unit takes the lock between `stop` and that `flock`, the wrapper exits silently, yet `start` still writes `bot.pid` (the dead wrapper's pid) and `bot.signature`, and `await_login` can succeed on the unit's login line, so `start` reports `started`. Afterwards `bot_pid` rejects the dead pid, `stop` cannot find the bot, and every later mismatched `start` exits 1 with "the bot runs outside this session's view". The acceptance tests never race the lock between `stop` and the wrapper's take, so none covered it.

Docs: `docs/guide.md` Answering questions from Discord

## Scope

- In `start` (scripts/question-bot.sh), before writing `bot.pid`, `bot.signature`, or the `--only` record, confirm that the wrapper it just spawned holds `bot.lock`. A wrapper that lost the lock must leave those records as they are (the winning bot's `run_foreground` records are untouched), and `start` must exit non-zero with a message saying another bot took the lock, without calling `stop` on the winner. How the wrapper reports the loss (exit status, a handshake file, a check of the lock owner) is the implementer's choice, but the wrapper's silent `exit 0` on lost lock must no longer read as success.
- `docs/guide.md` Answering questions from Discord and the header comments of `question-bot.sh`: check for statements that `start` always records the pid or reports success once a bot logs in; fix any that become untrue.
- Add a case to `tests/acceptance/test_question_bot_stale.py` (or a sibling `test_question_bot_*.py`) on `BotCase`, honoring CLAUDE.md teardown rules (kill each started wrapper's process group, tolerate a gone group, assert the lock is free). Existing tests keep their assertions.

**Out of scope:** changing `stop`, `run_foreground`, service install, or the login wait; fixing other races between the unit and manual starts.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] When another process takes `bot.lock` after `start`'s `stop` and before the new wrapper's lock take, `start` exits non-zero and its output says another bot holds the lock; it does not print `started`. The test must fail at the base, where `start` exits 0 and prints `started` (one way to produce the race: a `setsid` shim on PATH that takes the lock before running the real one).
- [ ] In that case `bot.pid`, `bot.signature`, and the `--only` record hold the winning holder's values or are absent; none holds the dead wrapper's pid or this start's signature. A test fails if `start` writes them regardless.
- [ ] After that failed `start`, a later `start` with a different board set, once the lock holder is a bot recorded the normal way, still finds it through `stop` (no "runs outside this session's view" exit). Pins the downstream symptom.
- [ ] The uncontended `start` still records `bot.pid` of the live wrapper and reports `started`; existing `test_question_bot_*.py` cases keep their assertions and pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-01 (review)

Source: reports/ENG-218-review-4.md; passed tips: none; bounced tip: 6ce89d1791fdb3b7891c4a1b38e35e871d0b2b71

### Required fixes

- [x] tests/acceptance/test_question_bot_stale.py:150 - Assert that `bot.signature` after the failed start equals the holder's signature, which the shim saves after the holder's start. First assert that it differs from what this start would write. This fails when question-bot.sh:223 moves above the :216 check. Run the scenario with `start --only <board>` too, as a second test sharing a helper or as a `subTest` row, and assert `bot.only` is absent afterwards. This fails when :224 moves above :216. Record both breaks in the mutation table.

## Rework 2 - 2026-12-01 (review)

Source: reports/ENG-218-review-6.md; passed tips: none; bounced tip: ca01889ce630ba85cc5525d587aaf81ce1ab57c9

### Required fixes

- [x] tests/acceptance/test_question_bot_stale.py:140 - (text) Replace the docstring with: """Runs `start` so its wrapper loses the lock to another bot; returns the start and the holder's pid."""
- [x] tests/acceptance/test_question_bot_stale.py:144 - Record the uncontended start's wrapper for teardown before the `stop` at :146, as `BotCase.start` does: `self.wrappers.append(int(self.read_state("bot.pid")))`.
- [x] ENG-218-implementer-5.md Mutation checks - Add a row for each of the items :166 and :176 (the test defs), and split the ":168 and :177" row into one row per item. Each row names a break and a failing line in that item's own traceback. Examples: :166 / :176 with question-bot.sh:223 or :224 moved above :216, failing at :156 / :157. :168 / :177 with the loss path's `exit 1` changed to `exit 0`, failing at :161.

