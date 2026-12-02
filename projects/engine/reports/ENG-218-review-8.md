# ENG-218 review 8

Branch eng-218-start-checks-bot-lock, tip b33d2dbf8f333695867978812b9c5b2384f55996, base origin/main. Full review of the branch, as the caller asked.
Diff: scripts/question-bot.sh (+14/-3), tests/acceptance/test_question_bot_stale.py (+63). Since review-6 (ca01889..b33d2db), only the test file changed.

## Rework 2 required fixes

All three landed:
- test:140: the `lose_the_lock` docstring matches the replacement text exactly. The docstring is true: the helper returns `done, holder` (:159).
- test:145: `self.wrappers.append(int(self.read_state("bot.pid")))` now records the uncontended start's wrapper, after :144 and before the `stop` at :147.
- Mutation rows: implementer-7 has one row each for :167, :177, :169, and :178. Each row names a break and a failing line inside that item's own traceback.

## Blocking findings

None.

## Acceptance criteria

1. **Pass.** question-bot.sh:216-220 exits 1 when the handshake file does not say `held`. It prints "another bot took the bot lock ..." on stderr before any record write or `started`. The test checks this at :162-164 through `assert_lost_start_fails`, which both tests run. The base record is in implementer-3: the test failed at the base on the non-zero-exit assertion (old :147). See the notes.
2. **Pass.** The writes at :222-224 come after the `held` check.
   - :165 shows the recorded pid is the live holder.
   - :157 shows `bot.signature` is the holder's. Its precondition :156 first shows that the holder's signature differs from the one this start writes.
   - :158 shows `bot.only` is absent. It can fail only in the `--only` test, which is where its mutation row fails.
3. **Pass.** test:170-174 covers a later start with the THIRD board set. A `bot_pid` break fails :173 (row carried from implementer-3/5).
4. **Pass.** The success path records `$!` (`wrapper`, :214, written at :222) and prints `started` (:227). No pre-existing test is edited: the test diff only adds lines after :116, and no other `test_question_bot_*.py` file changed. The implementer reports that the file's 6 tests pass. I did not run them, per the rule.
5. **Pass.** No INVARIANTS.md regressions (below).

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. The diff adds no gh call.
- No other invariant's `Paths:` match the diff.
- **LESSONS, state outside TMPDIR:** met. The handshake file is `mktemp "$state/bot.took.XXXXXX"` in the XDG state dir.
- **LESSONS, fail closed:** does not apply. The only removal is `rm -f` of this start's own temp file.
- **spec-checklist:**
  - The gh-call item holds.
  - Names are fine.
  - Nothing out of scope changed: `stop`, `run_foreground`, the service paths, and `await_login` are untouched.
  - No invented constant answers an open question. The 10 s wait reuses the loop shape from `stop()`, and the ticket and PROJECT.md have no open questions.
- **CONTEXT.md Key surfaces:** none touched.

## Mutation record

`mutation-items.sh <scratch> origin/main` prints `at b33d2dbf8f333695867978812b9c5b2384f55996 6bfce7e9045825c7`. That matches the hash quoted in implementer-7. There is no acceptance-test report, so I checked the rows one by one.

Every item has a row whose failing line lies in its own traceback: :144, :156, :157, :158, :162, :163, :164, :165, :167, :169, :173, :174, :177, :178.

Seven rows (:144, :156, :163, :164, :165, :173, :174) are marked "carried" from report 5. I accepted them, for two reasons:
- The code the breaks ran against (question-bot.sh) has not changed since report 5.
- The only change to the test since then is the setup line at :145. It runs after a successful :144 and only reads `bot.pid`, so it cannot change which assertion a carried break fails first. See the notes.

## Bug record

implementer-3 recorded the test failing at base SHA 24b6c97 with "0 == 0 : started ...", on the non-zero-exit assertion. That assertion names the bug.

## Lint

`commands.lint` exits 0 at the tip. That covers bash -n, py_compile, and shellcheck -S warning (shellcheck present).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- **Carried mutation rows.** These rows ran against the test before the one-line insertion at :145, and were not rerun. By reading the code, the insertion cannot change their outcome. A rerun would still make the record literal.
- **Base record layout.** The base record dates from the old test layout. Read against the base, the restructured test now first fails at :157: the base start writes its own signature over the holder's. That is still the bug's record write. Carried from review-6.
- **Wrong message on timeout** (carried). If the wrapper does not write the handshake file within 10 s, question-bot.sh:216-218 still says another bot took the lock. In that case a wrapper that later takes the lock would run unrecorded, and it would recreate the removed `bot.took.*` file.
- **Holder pid under the bug** (carried). `holder` comes from `bot.pid` (:152). Under a regression it is the dead loser's pid, so the real holder's group is never killed. The teardown lock assertion catches this, but the holder keeps running. Having the shim copy the holder's `bot.pid` would close this.
- **Direct `subprocess.run`** (carried). :150 duplicates `BotCase.script` (:49-51) to pass a modified PATH. An `env=` parameter on `script` would reuse it.
- **Docs.** docs/guide.md, Answering questions from Discord, never claims that `start` always records or succeeds. The header's "1 failure" covers the new exit. The only prose the diff adds is two docstrings, and both are true.

## Coverage

- **Read in full:**
  - scripts/question-bot.sh `start`, plus `stop`, `running`, `bot_pid`, and `run_foreground`.
  - tests/acceptance/test_question_bot_stale.py.
  - The ticket with Reworks 1-2, review-6, and implementers 3 and 7.
- **Callers:** callers of `start` (scripts/allow.sh, docs/guide.md, the manager via docs) treat a non-zero exit as failure. The new exit 1 falls under the existing "1 failure" code.
- **Conventions:** teardown follows `BotCase.stop` (test:56-63) and `BotCase.start` (:84-87). The two tests share the `lose_the_lock` and `assert_lost_start_fails` helpers rather than copying blocks.
- **REPO.md checklist:** applied Every diff and Scripts. I checked:
  - the usage header and exit codes;
  - git commands (unchanged);
  - destructive steps (none added);
  - login PATH (no dependence on it).
  Engine prompts, Bot, and Hook do not apply.
- **Not done:**
  - UI inspection: there is no UI, and `commands.preview` is empty.
  - Acceptance tests and mutations were not run, per the rule.
  - LSP is not available.

## Verdict
verdict: APPROVE
tip: b33d2dbf8f333695867978812b9c5b2384f55996
