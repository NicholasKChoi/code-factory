# ENG-218 review 4

Branch eng-218-start-checks-bot-lock, tip 6ce89d1791fdb3b7891c4a1b38e35e871d0b2b71, base origin/main. Full review.
Diff: scripts/question-bot.sh (+14/-3), tests/acceptance/test_question_bot_stale.py (+41).

## Blocking findings

1. tests/acceptance/test_question_bot_stale.py:138-150 - test - Criterion 2 requires that `bot.pid`, `bot.signature`, and the `--only` record each hold the winner's value or be absent, and that "a test fails if start writes them regardless". The test also claims this in its name (`..._leaves_the_winners_records`). It asserts only `bot.pid` (:150). Moving `echo "$sig" > "$sigfile"` (scripts/question-bot.sh:223) or the `--only` write (:224) above the handshake check at :216 fails no assertion. The later start at :153 uses a third board set, so its signature differs whatever `bot.signature` holds, and the test never runs `start --only`. A regression that writes this start's signature over the winner's would make the next matching start report `running` against the wrong bot, and that change would pass this test. - direction: 
   - **Signature:** have the shim save the holder's signature after its `start` (for example `cp "$state/bot.signature" "{bindir}/holder.sig"`, with the state path passed in). After the failed start, assert `read_state("bot.signature")` equals that saved value. Precondition: the two signatures differ. The failed start signs `{QUESTIONS.md}`, and the holder signs `{HOLDER.md, QUESTIONS.md}`, so assert the inequality first. Value before the break: the holder's signature. After moving question-bot.sh:223 above :216: this start's signature, so the assertion fails.
   - **`--only` record:** run the same scenario with `start --only <board>`. Use a second test that calls a shared helper, or `subTest` over `[]` / `["--only"]` with per-row teardown. Assert `read_state("bot.only") is None`. The plain holder start's `stop` removes `bot.only` and does not write it again, so the value before the break is absent. After moving question-bot.sh:224 above :216, it holds the `--only` board path, so the assertion fails.
   - Add both breaks to the mutation record.

## Acceptance criteria

1. Lost lock exits non-zero, says another bot holds the lock, no `started`: **pass**. question-bot.sh:216-220 exit 1 with "another bot took the bot lock ..." on stderr. Test :147-149 cover it. The base-failure record shows a failure at :147 (`0 == 0 : started ...`).
2. pid, signature, and `--only` record hold the winner's values or are absent: **code pass, test fail**. The writes at :222-224 come after the `held` check, so in code nothing is written on loss. Only `bot.pid` is tested (finding 1).
3. A later start with a different board set finds the holder through `stop`: **pass**. Test :151-155. Break `bot_pid` returns 1 fails :154.
4. The uncontended start still records the live wrapper's pid and reports `started`; existing cases keep their assertions: **pass**. The wrapper writes `held` and :222 records `$!`. No pre-existing test is edited. I did not run the suite, by the rule. The implementer reports all test_question_bot_*.py passing.
5. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Merging stays gated (Paths scripts/**): **holds**. There is no gh call in the diff.
- No other invariant's Paths match. The LESSONS entry on state shared between processes is met: the handshake file is in `$state` (the XDG state dir), not TMPDIR.
- spec-checklist: the "no gh pr create/ready/merge" item holds. Names match. Nothing is out of scope: `stop`, `run_foreground`, the service paths, and `await_login` are untouched.

## Bug record and mutation record

- **Bug regression at base:** recorded at base 24b6c97, failing at test_question_bot_stale.py:147 on the non-zero-exit assertion, which names the bug. Accepted.
- **Mutation items:** `mutation-items.sh` over origin/main gives `at 6ce89d1 30acb8a110fa6709`, equal to the implementer's quoted hash. There is no acceptance-test report. Every item has a row: :138, :147, :148, :149, :150, :154, :155. Each row's failing line is the item's own.

## Lint

`commands.lint` exits 0: bash -n, py_compile, and shellcheck -S warning are all clean.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- question-bot.sh:215-220: when the handshake does not arrive within 10 s (a wrapper slow to start under load), `start` exits 1 and says another bot took the lock. That is false in this case, and a wrapper that later takes the lock runs unrecorded. Its `echo held > "$TOOK"` then also recreates the removed `bot.took.*` file. This only happens in a pathological case, since `flock -n` returns at once. A message that names the timeout separately (an empty file) would be accurate.
- test :143-144 calls `subprocess.run` directly to pass a modified env, instead of `self.script`. An `env=` parameter on `BotCase.script` would reuse it. This is minor.
- Docs: docs/guide.md, Answering questions from Discord, has no claim that `start` always records the pid. The header's "1 failure" exit covers the new exit. The diff adds no doc sentences or comments.

## Coverage

- **Read in full:** scripts/question-bot.sh at the tip, tests/acceptance/test_question_bot_stale.py, and docs/guide.md lines 385-434.
- **Conventions:** the wait loop matches `stop()` (question-bot.sh:70). The test follows `BotCase` teardown: the holder pid and the later wrapper are appended to `self.wrappers`, and their groups are killed in `stop` (test:56-63).
- **Not done:** UI inspection (no UI, `commands.preview` empty). Acceptance tests were not run, by the rule.
- **REPO.md checklist:** Every diff and Scripts were applied. The usage header matches the exit behaviour. No destructive step was added. The git commands are unchanged.

## Required fixes

- [ ] tests/acceptance/test_question_bot_stale.py:150 - Assert that `bot.signature` after the failed start equals the holder's signature, which the shim saves after the holder's start. First assert that it differs from what this start would write. This fails when question-bot.sh:223 moves above the :216 check. Run the scenario with `start --only <board>` too, as a second test sharing a helper or as a `subTest` row, and assert `bot.only` is absent afterwards. This fails when :224 moves above :216. Record both breaks in the mutation table.

## Verdict
verdict: REQUEST_CHANGES
tip: 6ce89d1791fdb3b7891c4a1b38e35e871d0b2b71
text-only: no
