# ENG-207 review 6

Full review of `eng-207-taken-leftover-pid-reuse` at 857827bc against `origin/main` (dfb625c0). Two commits: e5543405 (the identity lookup, parse, take name and tests) and 857827bc (pins `LC_ALL=C TZ=UTC0` on the `ps` read). Files: `bot/run.py`, `bot/tests/test_discord.py`, `tests/acceptance/test_take_request.py`.

## Blocking findings

- bot/tests/test_discord.py:1261 - test - `test_a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered` never checks that the malformed taken file is still there after the sweep. Its name says the file "is skipped", and criterion 4 says the test must fail "if the malformed one is started, removed, or stops the sweep". The test only checks the warning log and the starts, so it cannot catch the "removed" case. I confirmed this in the review scratch. I added `os.remove(os.path.join(folder, name))` before `continue` in the skip branch of `leftovers` (bot/run.py:284-285). That is a plausible wrong implementation that cleans up malformed names. The test's current assertions still pass under that break. The sibling `test_a_taken_file_not_named_for_a_pid_is_skipped` (test_discord.py:1139) does check that the file survives. - Why it matters: a sweep that deletes a malformed leftover loses the request's drive. That is the "No owner answer is lost" invariant, and nothing would catch it. - Direction: add `self.assertEqual(self.contents(path), FULL_REQUEST)` after line 1261, inside the subTest. Precondition: `self.leftover` writes `FULL_REQUEST` at `path` before the sweep. The value is `FULL_REQUEST` at the tip and `None` under the break above. I ran both. The assertion passes at the tip and fails at the new line in both rows (`None != 'at=...source=Discord\n'`). Add a row for this break to the mutation record.

## Acceptance criteria

1. Reused pid recovered, same-identity leftover left alone: **pass**. Covered by test_discord.py:1200 and test_take_request.py:315. Both leftovers are placed in one setup. The test asserts one lean start and that only `kept` remains, so "every leftover dead" fails it (mutation row :1211).
2. Unreadable identity and pid-only leftover kept while their pid runs, reused one recovered: **pass**. Covered by test_discord.py:1213. Rows exist for "unreadable counts dead" and "pid-only dead".
3. Own take named with identity, or pid-only when unreadable, with no placeholder, and not recovered by another bot while the taker runs: **pass**. Covered by test_discord.py:1225. A real second-bot process runs mid-take. The `.None` placeholder row and the "take fails" row are both recorded.
4. Malformed identity part skipped and logged, another project's well-formed dead leftover recovered: **pass for the code** (bot/run.py:282-285, `partition` plus `IDENTITY.fullmatch`). **The test is short**: it cannot fail when the malformed file is removed (blocking finding above).
5. Recoverer's own claim: (a) recovered once its pid is reused, (b) left alone while it runs: **pass**. Covered by test_discord.py:1265. A real `other_bot` dies mid-recovery, and the test patches liveness and identity for that pid.
6. Real lookup on both sources, unpatched: **pass**. Covered by test_take_request.py:293. It checks two reads of one process, processes started 1.2 s apart, an odd comm `a b) c`, and the identity shape. I traced the `partition` mutation: the shifted fields put `itrealvalue` (always 0) at index 19, so the two odd-named processes read equal and :306 fails.
7. Two real processes with the real bot: **pass**. Covered by test_take_request.py:315.
8. ENG-191 assertions still hold: **pass**. I ran `RequestLoopTest` under a discord stub and all 30 passed. For `TakeRequestCase` (14 run, OK) I rely on the implementer's record; review does not run acceptance tests. No pre-existing assertion changed. Only the `leftover` helpers gained an optional `identity` argument whose default keeps the old name.
9. No INVARIANTS.md regressions: **pass** (below).

## Invariants

- **No owner answer is lost** (bot/**): holds, apart from the test gap above.
  - `pid_running` (bot/run.py:257-270) treats an unreadable identity as live (`now is None or now == identity`).
  - A `PermissionError` pid falls through to the identity check, as the Scope says.
  - A pid-only name keeps the old rule.
  - The bot's own take is live: same pid, and the same identity read from `/proc/self`.
  - The atomic rename, `covered`, the hold check and precedence are unchanged.
  - `/proc/<pid>/stat` field 19 after the last `)` is `starttime` (field 22 overall). That is correct.
  - `ps` runs with locale and time zone pinned, so bots in different time zones agree on one process's identity.
- **Rules agree across agents**, **Merging stays gated**, **Plugin paths stay portable**: not touched (no prompt, script or gh step in the diff).
- spec-checklist: Key surfaces are not touched. Nothing in Out of scope is implemented (no change to `drive-loop.sh`, `control.py`, `lock.sh` or the request format beyond the taken name). No invented constants: `PS_TIMEOUT = 5` is not an open question. The Discord answer path is unchanged.

## Bug regression record

- The implementer's base run shows test_discord.py:1262 (malformed/well-formed) and :1277 failing on their own assertions at dfb625c0.
- The reused-pid tests (:1200, :1213, :1225, acceptance :293/:308/:315) error at the base in setup, on the missing `run.start_identity`. They do not fail on an assertion there.
- The record makes up for this with "base behavior" mutation rows: `:283 -> dot`, which skips every identity name as the base does. Under that row the bug's own assertions fail (:1210, :1222, :1246, :1262, acceptance :324).
- I accept this record, because those tests need the identity API the fix adds to place a same-identity leftover. See notes.

## Mutation record

- I ran `mutation-items.sh` over origin/main..HEAD. It printed `at 857827bc... 0fa6c04332fe6ebb`, which equals the hash quoted in reports/ENG-207-implementer-5.md. No acceptance-test report of ENG-207 exists.
- Every item the script prints has a row, and each row's failing `file:line` is the item's own.
- Rejected-alternative and base-behavior breaks are present where a name states a choice: last `)` not first, hex-encoded not raw, a pinned time zone, "unreadable counts dead", and "every leftover dead".

## Lint

`commands.lint` (bash -n, py_compile, shellcheck) passed with exit 0.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- bot/run.py:234 - `ps_start` calls a blocking `subprocess.run` (timeout up to 5 s) from `leftovers`. That runs inside `request_loop` on the Discord client's event loop (run.py:402). The nearby code uses `asyncio.create_subprocess_exec` (run.py:97, run.py:170, slash.py:25). This only runs on non-Linux and only for an identity-named leftover whose pid is running, and `ps` is normally fast, so the impact is small. A hung `ps` would stall interaction handling for up to 5 s per leftover. Consider making the lookup async, or using `asyncio.to_thread`, in a follow-up.
- test_discord.py:1291 - the "left alone while it runs" row asserts only `self.starts == []`, not that the file remains. Recovery always starts a drive here (covered is False), so the check works. `self.assertEqual(self.request_files(b), files)` would match the name exactly.
- `/proc` start time counts clock ticks since boot. After a reboot, a pid that collides with the same tick count would read as live. That is the pre-fix behavior (a wait, not a double start), so it is not a loss path.
- The setup-only failure of the reused-pid tests at the base is explained above. They cannot be written without the identity API the fix adds.
- `test_a_leftover_of_a_running_process_is_left_alone` (test_take_request.py:188) still starts its own `sleep` inline, while the new `sleeper` helper does the same thing. This is harmless, and the ticket keeps existing setups unchanged.

## Coverage

- Read in full: the diffs of `bot/run.py`, `bot/tests/test_discord.py` and `tests/acceptance/test_take_request.py`, plus the surrounding `take`, `recover`, `take_request`, `start_up` and the `RequestLoopTest`/`TakeRequestCase` helpers.
- Checked the scope of the docstring changes. `docs/` and `README.md` hold no `.taken` or `pid_running` text.
- REPO.md Review checklist:
  - Every diff: no REPO.md field or state format change, and no prompt.
  - Bot: no interaction handler changed. No new background task; the only subprocess is the bounded `ps`.
  - Board edits: untouched.
- REVIEW.md does not exist at the repo root.
- Not reviewed: the `ps` source on macOS/BSD. The ticket lists this as an unverified assumption.

## Required fixes

- [ ] bot/tests/test_discord.py:1261 - after the `assertIn` on the log, inside the subTest, add `self.assertEqual(self.contents(path), FULL_REQUEST)`, so the test fails when `leftovers` removes a malformed taken file. Break to record: add `os.remove(os.path.join(folder, name))` before `continue` in the skip branch at bot/run.py:284-285. The value is FULL_REQUEST at the tip and None under the break. Add the row to the mutation record.

## Verdict

verdict: REQUEST_CHANGES
tip: 857827bc8cde17c30be029d1982acfd6d9209d3d
text-only: no
