# ENG-218 review 6

Branch eng-218-start-checks-bot-lock, tip ca01889ce630ba85cc5525d587aaf81ce1ab57c9, base origin/main. This is a full review of the branch, done against the Rework 1 required fix, as the caller asked.
Diff: scripts/question-bot.sh (+14/-3), tests/acceptance/test_question_bot_stale.py (+62). The rework delta (6ce89d1..ca01889) changes only the test file.

## Rework 1 required fix

The fix landed in substance:
- The shim saves `holder.signature` after the holder's start (test:127).
- The test asserts that it differs from the loser's own signature (:155), then that `bot.signature` equals it (:156).
- A second test runs `start --only` through the shared helper `lose_the_lock(*flags)`, and the test asserts that `bot.only` is absent (:157).

The breaks from review-4 are now caught:
- Moving question-bot.sh:223 above :216 makes the loser write its own signature over the holder's (`sig` = {QUESTIONS.md}, against the holder's {HOLDER.md, QUESTIONS.md}). :156 then fails.
- Moving :224 above :216 writes the `--only` board after the holder's `stop` removed it. :157 then fails.

The preconditions hold:
- `self.script("stop")` at :146 removes the `bot.only` written by the `--only` start at :144 (question-bot.sh:75).
- The holder's plain start does not write it again.

Three new defects came in with the rework (below).

## Blocking findings

1. tests/acceptance/test_question_bot_stale.py:140 - contract (text) - The `lose_the_lock` docstring says the helper "returns the start, the holder's pid and the signature this start would have written". It returns only `(done, holder)` (:158). The implementer's Doc claims list says the sentence is true. A reader who unpacks three values gets a ValueError. Direction: replace the docstring with `"""Runs `start` so its wrapper loses the lock to another bot; returns the start and the holder's pid."""`. Facts kept: the helper runs `start` so its wrapper loses the lock to another bot, and it returns the start and the holder's pid. Fact dropped (the defect): it returns the signature.
2. tests/acceptance/test_question_bot_stale.py:144 - contract - The uncontended `start` that the rework added spawns a bot wrapper, and its pid never goes into `self.wrappers`. The `stop` at :146 ignores its exit status. If that stop fails, nothing kills the wrapper's process group: the teardown `stop` (:57) acts on `bot.pid`, which by then names the holder. Ticket Scope requires "kill each started wrapper's process group", and CLAUDE.md requires a cleanup that kills every started wrapper's group. `BotCase.start` (:84-87) records the pid for exactly this reason. Direction: after the :144 start, append the wrapper pid the way `BotCase.start` does, before the `stop`: `self.wrappers.append(int(self.read_state("bot.pid")))`.
3. ENG-218-implementer-5.md Mutation checks - test - The hash matches (`mutation-items.sh` over origin/main gives `at ca01889 631319c731b54c00`, the same as the quoted hash), so the rows were checked line by line.
   - Items :166 (test def `test_start_that_lost_the_lock_fails_and_leaves_the_winners_records`) and :176 (test def `test_only_start_that_lost_the_lock_leaves_no_only_record`) have no row.
   - The combined row ":168 and :177" gives "the rows above" as its failing line, not its own `file:line`.
   - Direction: add one row per item, each with a break and the failing line in that item's own traceback. For example:
     - :166: move question-bot.sh:223 above :216; it fails at :156, reached from :167.
     - :176: move :224 above :216; it fails at :157, reached from :177.
     - :168: change the loss path's `exit 1` to `exit 0`; it fails at :161, reached from :168.
     - :177: the same break; it fails at :161, reached from :177.

## Acceptance criteria

1. **Pass.** A lost lock makes `start` exit non-zero and say another bot holds the lock; it does not print `started`. question-bot.sh:216-220 exits 1 with "another bot took the bot lock ..." on stderr, before any record write or `started`. Test :161-163 checks this through `assert_lost_start_fails`.
   - The earlier base record failed on the old non-zero-exit assertion.
   - Reading the restructured test against the base: the base start writes its own signature, so the test now fails first at :156. That assertion is on the bug's record write, which the ticket's Context names. See the notes.
2. **Pass.** `bot.pid`, `bot.signature`, and the `--only` record hold the winner's values or are absent.
   - The writes at question-bot.sh:222-224 follow the `held` check.
   - :164 shows the pid is the live holder, :156 that the signature is the holder's, and :157 (in the `--only` test) that `bot.only` is absent.
3. **Pass.** A later start with a different board set finds the holder through `stop`. Test :169-173 covers it; the record's `bot_pid` break fails :172.
4. **Pass.** The uncontended start still records the live wrapper's pid and reports `started`.
   - On the success path, `echo "$wrapper" > "$pidfile"` (:222) records `$!`.
   - No pre-existing test is edited (the diff only adds lines after :116).
   - I did not run the suite, by the rule. The implementer reports that the file's 6 tests pass.
5. **Pass.** No INVARIANTS.md regressions (below).

## Invariants touched

- Merging stays gated (Paths scripts/**): **holds**. The diff has no gh call.
- No other invariant's `Paths:` match.
- The LESSONS entry on shared state is met: the handshake file is `mktemp "$state/bot.took.XXXXX"` in the XDG state dir, not in TMPDIR.
- The fail-closed LESSONS entry does not apply: the diff adds no destructive step.
- spec-checklist:
  - The gh-call item holds.
  - The names are fine.
  - Nothing is out of scope: `stop`, `run_foreground`, the service paths, and `await_login` are unchanged.
  - No invented constant answers an open question: the 10 s wait reuses `stop()`'s loop shape, and PROJECT.md has no open questions.

## Bug record and mutation record

- **Bug regression at base:** the record is in the earlier implementer pass, at :147 of the old layout. The test has been restructured since, and this pass did not rerun it at the base. See the notes.
- **Hash:** equal, `631319c731b54c00`. There is no acceptance-test report.
- **Rows checked:**
  - Correct: :144, :155, :156, :157, :161, :162, :163, :164, :172, :173. Each fails on its own line.
  - Not correct: :166, :176, :168, :177 (finding 3).

## Lint

`commands.lint` exits 0 at the tip: bash -n, py_compile, and shellcheck -S warning are all clean.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- **Base record.** The test now fails at the base first on :156, the signature assertion, instead of the recorded non-zero-exit assertion. The failure still names the bug: the base writes this start's records over the winner's. Since the implementer must add mutation rows anyway, rerunning `test_start_that_lost_the_lock_fails_and_leaves_the_winners_records` at the base and recording its failing line would make the record current.
- **Holder pid.** `holder` comes from `bot.pid` (:151), so under the bug the test records the dead loser's pid, and the real holder's wrapper is never group-killed. The teardown lock assertion fails, but the wrapper keeps looping. If the shim also copied the holder's `bot.pid` (as it now does `bot.signature`), the test could record the real holder in every case.
- **Wrong message on timeout** (carried from review-4). On a 10 s handshake timeout, question-bot.sh:216-218 says that another bot took the lock, which is not true in that case.
- **Direct `subprocess.run`** (carried from review-4). :149 calls `subprocess.run` directly to pass a modified PATH. An `env=` parameter on `BotCase.script` would reuse the helper.
- **Docs.** docs/guide.md, Answering questions from Discord, makes no claim that `start` always records or always succeeds, and the header's "1 failure" covers the new exit. The diff adds no doc sentence except the docstrings: `shim_setsid`'s is true, and `lose_the_lock`'s is not (finding 1).

## Coverage

- **Read in full:** scripts/question-bot.sh at the tip, tests/acceptance/test_question_bot_stale.py, the ticket with Rework 1, review-4, implementer-3, and implementer-5.
- **Conventions:**
  - Teardown follows `BotCase.stop` (test:56-63), except for finding 2.
  - The helper and two-test split follow the shared-helper direction from review-4.
- **REPO.md checklist:** applied Every diff and Scripts. The usage header and exit codes are consistent, no destructive step was added, git commands are unchanged, and nothing depends on the login PATH. Engine prompts, Bot, and Hook do not apply.
- **Not done:**
  - UI inspection: there is no UI, and `commands.preview` is empty.
  - Acceptance tests were not run, by the rule.

## Required fixes

- [ ] tests/acceptance/test_question_bot_stale.py:140 - (text) Replace the docstring with: """Runs `start` so its wrapper loses the lock to another bot; returns the start and the holder's pid."""
- [ ] tests/acceptance/test_question_bot_stale.py:144 - Record the uncontended start's wrapper for teardown before the `stop` at :146, as `BotCase.start` does: `self.wrappers.append(int(self.read_state("bot.pid")))`.
- [ ] ENG-218-implementer-5.md Mutation checks - Add a row for each of the items :166 and :176 (the test defs), and split the ":168 and :177" row into one row per item. Each row names a break and a failing line in that item's own traceback. Examples: :166 / :176 with question-bot.sh:223 or :224 moved above :216, failing at :156 / :157. :168 / :177 with the loss path's `exit 1` changed to `exit 0`, failing at :161.

## Verdict
verdict: REQUEST_CHANGES
tip: ca01889ce630ba85cc5525d587aaf81ce1ab57c9
text-only: no
