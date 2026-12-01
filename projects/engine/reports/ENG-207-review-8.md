# ENG-207 review 8

I reviewed the whole branch `eng-207-taken-leftover-pid-reuse` at 6aa682f5 against `origin/main` (dfb625c0), and checked it against Rework 1's Required fixes. The branch has three commits:

- e5543405: the identity lookup, the name parse, the take name, and their tests.
- 857827bc: pins `LC_ALL=C TZ=UTC0` on the `ps` read.
- 6aa682f5: the rework.

The rework adds one assertion at bot/tests/test_discord.py:1262. `bot/run.py` and `tests/acceptance/test_take_request.py` have not changed since 857827bc, which review 6 read in full. I re-read the full diff of all three files.

## Blocking findings

None.

## Rework 1 Required fixes

- [x] bot/tests/test_discord.py:1261: landed as specified. `self.assertEqual(self.contents(path), FULL_REQUEST)` is at :1262, inside the subTest, right after the `assertIn` on the log. The commit touches nothing else (`git diff 857827bc..HEAD` is that one line).
  - I ran the dictated break in the review scratch: `os.remove(os.path.join(folder, name))` before `continue` at bot/run.py:284-285. Both subTest rows failed at test_discord.py:1262 with `None != 'at=...source=Discord\n'`. After resetting the break, `git diff --exit-code` was clean.
  - Implementer report 7 records the row.

## Acceptance criteria

1. A reused-pid leftover is recovered and a same-identity leftover is left alone: **pass**. Covered by test_discord.py:1200 and test_take_request.py:315. The "every leftover dead" row fails at :1211 and :325.
2. A leftover with an unreadable identity, and a pid-only leftover, are kept while their pid runs; a reused-pid leftover in the same setup is recovered: **pass**. Covered by test_discord.py:1213. Rows exist for "unreadable counts dead" and for "pid-only dead while running".
3. The take is named with the bot's own identity, or pid-only when that is unreadable; it is not recovered by another bot while the taker runs: **pass**. Covered by test_discord.py:1225. Rows exist for the `.None` placeholder and for "the take fails".
4. A malformed identity part is skipped and logged, and another project's well-formed leftover is recovered: **pass**. The code is at bot/run.py:281-285. The test now fails when the malformed file is removed (:1262). It also fails when the file is started (:1263) and when the sweep stops (the good project's start at :1263).
5. The recoverer's own claim is recovered once its pid is reused, and left alone while it runs: **pass**. Covered by test_discord.py:1266.
6. The real identity lookup works on both sources with nothing patched: **pass**. Covered by test_take_request.py:293 and :308. The first-`)` mutation fails at :306.
7. Two real processes with the real bot: **pass**. Covered by test_take_request.py:315.
8. The ENG-191 assertions still hold: **pass**.
   - `RequestLoopTest`: I ran it under a discord stub and all 30 tests passed.
   - `TakeRequestCase`: I relied on the implementer's run, since review does not run acceptance tests.
   - No pre-existing assertion changed. Only the `leftover` helpers gained an optional `identity` argument, and its default keeps the old name.
9. No INVARIANTS.md regressions: **pass** (see below).

## Invariants

- **No owner answer is lost** (bot/**): holds.
  - An unreadable identity counts as live (bot/run.py:267).
  - A `PermissionError` falls through to the identity check.
  - A pid-only name keeps the old rule.
  - The atomic rename, `covered`, the hold check, and precedence are unchanged.
  - A malformed leftover is now tested to survive the sweep.
- **Rules agree across agents**, **Merging stays gated**, **Plugin paths stay portable**: not touched. The diff has no prompt, no script, and no gh step.
- spec-checklist:
  - Key surfaces are not touched.
  - Nothing out of scope is implemented.
  - No open question is answered with an invented constant (`PS_TIMEOUT = 5` answers none).
  - The Discord answer path is unchanged.

## Bug regression record

Unchanged since review 6, which accepted it.

- The base run (report 5) has the malformed/well-formed test failing on its starts assertion, which is now :1263.
- The reused-pid tests need the identity API the fix adds. At the base they are backed by "base behavior" mutation rows, which fail on the bug's own assertions.

## Mutation record

- `mutation-items.sh` over origin/main..HEAD prints `at 6aa682f5... bd34f35e5ced01dc`. This equals the hash quoted in report 7.
- No acceptance-test report of ENG-207 exists.
- Rows for items at or below test_discord.py:1249, and for all test_take_request.py items, come from report 5. Neither those tests nor bot/run.py changed after that record.
- Report 7 covers the items from :1251 on, with their shifted line numbers.
- Every item the script prints has a row, and each row fails at the item's own `file:line`.

## Lint

`commands.lint` exited 0. It covers bash -n, py_compile, and shellcheck.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- bot/run.py:234: `ps_start` calls a blocking `subprocess.run` (up to 5 s) on the event loop. This only happens on non-Linux, for an identity-named leftover whose pid is running. `asyncio.to_thread` would fix it in a follow-up. Carried over from review 6.
- test_discord.py:1292: the "left alone while it runs" row asserts only `self.starts == []`. That suffices, because recovery always starts a drive here. `self.assertEqual(self.request_files(b), files)` would be more exact. Carried over from review 6.
- `/proc` start time counts clock ticks since boot. After a reboot, a pid that collides with the same tick value reads as live. That leaves the pre-fix wait, not a double start.

## Coverage

- Read in full:
  - the diffs of `bot/run.py`, `bot/tests/test_discord.py`, and `tests/acceptance/test_take_request.py`;
  - the rework delta.
- Checked that the acceptance module docstring and the `DRIVER` comment do not name the taken-name shape. `docs/` and `README.md` hold no `.taken` or `pid_running` text.
- REPO.md Review checklist:
  - Every diff: no REPO.md field changed and no prompt.
  - Bot: no interaction handler changed. The only new subprocess is the bounded `ps`.
- The background `sleep` children in the acceptance file are direct children with `kill`/`wait` cleanups, not wrappers.
- REVIEW.md does not exist.
- Not reviewed: the `ps` source on macOS/BSD. The ticket lists this as an unverified assumption.

## Verdict

verdict: APPROVE
tip: 6aa682f5ddd0184faac5b50ed3688d79c61f98e3
