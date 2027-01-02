# ENG-333 implementer report 15 (Re-spec 3)

- Ticket: ENG-333, Batch quiet drive-end notices into one digest message
- Branch: eng-333-drive-notices-digest
- Tip: bb95bf0df0bf21fd3f6f0dd0cf16b5f2057d6350 (one new commit on e60c851f)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-333-drive-notices-digest

Re-spec 3 says the branch work stands and asks only for the new test rows, so this pass changes nothing but the test file. `checkout.py task` reused the checkout, and the tip stayed at e60c851f. The checkout had no `origin/eng-333-drive-notices-digest` ref, so the own-commit check was skipped (common.md Skips).

## Files touched

- `tests/acceptance/test_drive_end_sweep.py`: new class `DigestUrgentTest` at the end of the file, with one two-row test (pass cap, interrupted). It sits at the end so no existing item's line moves.

## Tests

- `DigestUrgentTest.test_a_cap_or_interrupted_end_posts_in_its_own_sweep_and_drops_its_held_pause_entry`: each row writes a pending file that holds a pause entry (`end` running, `cls` pause) for the log. It then runs one digest sweep with the clock at `T0`, where `first == last == T0`, so the flush is never due. It asserts:
  - exactly one message posts in that sweep, with the base heading: `**cap: drive stopped**: stopped at the 20-pass cap` for the cap row, `**interrupted: drive interrupted**` for the interrupted row;
  - afterwards the pending file holds no log.
  - The interrupted row is a log 200 s old with no `ended` line and no drive lock, so it is past `OLD_SECONDS` (120) and newer than `started` (now - 400).
- `tests/acceptance/test_drive_end_sweep.py` alone: 41 tests, OK.
  - Command: `python3 scripts/run-command.py <checkout> "timeout 580 python3 -m unittest discover -s tests/acceptance -p test_drive_end_sweep.py"`.
  - `commands.acceptanceSetup` is empty, so no setup ran first.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 162 tests, OK. This ran at the first commit of this pass. After that only the acceptance test file changed.

## Pre-existing tests edited

None.

## Doc claims

None added or changed.

## Pinned outputs

- `DigestUrgentTest` row `interrupted`: the heading `**interrupted: drive interrupted**` has no reason. That is what `drive_notice` gives today for an interrupted log whose last class is `pause`. The inputs are the lines `PASS`, `pause("12:30")`, age 200 s, and no lock.
- Row `cap`: `**cap: drive stopped**: stopped at the 20-pass cap`. The input is the line `10:30 stopped at the 20-pass cap` plus `ENDED`.

## Mutation checks

`at bb95bf0df0bf21fd3f6f0dd0cf16b5f2057d6350 7867807f23ef096c`

**Why some rows were rebuilt.** Since reports 7 and 10, commit e9b17ba0 added `DigestRepostTest` and simplify (e60c851f) moved lines. Every item from `test_drive_end_sweep.py:812` to the end of the file therefore has a new line or text, so all of them were re-broken this pass against the current `bot/run.py`. Items above line 812 did not change in line or text. Their rows stand in ENG-333-implementer-7.md.

**One assertion was deleted.** My new test first had an `assertEqual(list(result["pending"]["1"]["logs"]), [log])` precondition. It reads back the file the test itself wrote, so no production break can fail it. The `no held-entry drop` break on line 957 shows the entry was loaded.

**Scratch.** The breaks ran in the `mutate-ENG-333` scratch, created with `checkout.py scratch ... mutate-ENG-333 eng-333-drive-notices-digest eng-333-drive-notices-digest` at bb95bf0.
- The task checkout was clean, so nothing was copied in and nothing was committed in the scratch.
- There was no provisioning: the stdlib only, no lockfile, and no codegen.
- Each break was applied to `bot/run.py` by substitution, its one test ran, and the file was reset with `git checkout -- bot/run.py` and `git diff --exit-code`.

**`tree-record.py` of the task checkout.** Both records show an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, so they match:
- before the scratch was created;
- after `checkout.py remove` (which printed `removed`).

Cells: `R:` is `bot/run.py`, and `S:` is `tests/acceptance/test_drive_end_sweep.py`.

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_drive_end_sweep.py:812 | R:781 `digest.remove(posted, now)` becomes `pass` | | S:816 |
| claim S:812 | "a posted digest is not posted again on later sweeps": R:781 no remove after the post | | S:816 |
| claim S:812 | later sweeps leave nothing pending: R:534 `remove` does not save | | S:817 |
| tests/acceptance/test_drive_end_sweep.py:816 | R:781 `pass` (posts [2, 3, 4, 5]) | | S:816 |
| tests/acceptance/test_drive_end_sweep.py:817 | R:534 `self.save()` dropped from `remove` | | S:817 |
| tests/acceptance/test_drive_end_sweep.py:821 | R:732 `len(entries) == 0` | the several-entry text for one entry | S:831 |
| claim S:821 | "posts the text of its notice without a digest": R:732 `== 0` | | S:831 |
| tests/acceptance/test_drive_end_sweep.py:829 | R:603 `waiting_items` returns `[]` | | S:829 |
| tests/acceptance/test_drive_end_sweep.py:831 | R:732 `== 0` | | S:831 |
| tests/acceptance/test_drive_end_sweep.py:833 | R:747-748 dedupe by `item.id` alone | by id, not (project, id) | S:853 (row two projects) |
| claim S:833 | "one message" (one mention): R:745 each drive line prefixed with `transport.mention` | | S:853 (both rows) |
| claim S:833 | "with one list": R:749 each waiting line prefixed `Waiting on you:\n` | a list per item | S:853 (both rows) |
| claim S:833 | "deduped per project": R:747-748 dedupe by id only | by id | S:853 (row two projects) |
| claim S:833 | drive lines in pending order: R:739 `for _, entry in sorted(entries.items())` | sorted by path | S:853 (row two projects) |
| claim S:833 | one Q id of one project once: R:747 `if True:` (no dedupe) | | S:853 (both rows) |
| tests/acceptance/test_drive_end_sweep.py:837 | row two projects: R:749 prefix never (`""`); row one project: R:749 prefix always (`f"{title}: "`) | always / never prefix | S:853 (each row) |
| tests/acceptance/test_drive_end_sweep.py:853 | R:749 prefix `""` | | S:853 |
| tests/acceptance/test_drive_end_sweep.py:856 | R:688 + R:704 + R:733: notice text rendered at hold time into `HELD_TEXT[path]` and returned by `digest_notice` for that path | the board as it was at hold time, not at flush | S:863 |
| claim S:856 | "read from the board at flush time": the hold-time snapshot above | snapshot | S:863 |
| tests/acceptance/test_drive_end_sweep.py:862 | R:518 `"new": []` | | S:862 |
| tests/acceptance/test_drive_end_sweep.py:863 | hold-time snapshot | snapshot | S:863 |
| tests/acceptance/test_drive_end_sweep.py:866 | R:750-757 stages swapped: cut drive lines first, then waiting lines | drives first | S:888 (row waiting lines) |
| claim S:866 | "cuts waiting lines first": stages swapped | drives first | S:888 |
| claim S:866 | "then drive lines": R:754 `for d in ():` | | S:892 |
| tests/acceptance/test_drive_end_sweep.py:871 | both rows: stages swapped | drives first | S:888 (row waiting lines), S:891 (row drive lines) |
| tests/acceptance/test_drive_end_sweep.py:881 | R:752 `len(text) <= budget + 100` | | S:881 |
| tests/acceptance/test_drive_end_sweep.py:886 | R:751 `len(waits)` as the cut count | | S:886 |
| tests/acceptance/test_drive_end_sweep.py:888 | stages swapped | drives first | S:888 |
| tests/acceptance/test_drive_end_sweep.py:889 | R:750 `for k in (len(waits), 0):` (all waiting lines or none) | | S:889 |
| tests/acceptance/test_drive_end_sweep.py:891 | R:755 `len(drives) - d - 1` | | S:891 |
| tests/acceptance/test_drive_end_sweep.py:892 | R:754 `for d in ():` | | S:892 |
| tests/acceptance/test_drive_end_sweep.py:896 | R:506-508 return the old file's first, last, and logs on a layout mismatch | keep the old entries | S:917 (row wrong entry) |
| claim S:896 | "missing ... starts empty" (no warning): R:501-502 warn on a missing file | | S:913 (row missing) |
| claim S:896 | "unusable ... starts empty": keep the old entries | | S:917 |
| claim S:896 | "and the next add replaces it": keep the old entries | | S:917 |
| tests/acceptance/test_drive_end_sweep.py:904 | row missing: warn when missing; row not json: R:504 warning logged twice; row wrong entry: R:482 `valid_digest` skips `valid_held`; row extra key: R:480 `set(data) >=` | a superset, not equal keys | S:913 (each row) |
| tests/acceptance/test_drive_end_sweep.py:913 | R:504 warning logged twice | | S:913 |
| tests/acceptance/test_drive_end_sweep.py:915 | R:507 layout warning says `unreadable` | | S:915 |
| tests/acceptance/test_drive_end_sweep.py:917 | R:508 keep the old entries | | S:917 |
| tests/acceptance/test_drive_end_sweep.py:919 | R:774 post only entries whose log exists (return when none) | drop the entries of deleted logs | S:924 |
| claim S:919 | "a deleted log still posts": R:774 exists filter | | S:924 |
| claim S:919 | "an unserved project still posts": R:774 post only entries of served projects | | S:940 (both rows) |
| tests/acceptance/test_drive_end_sweep.py:923 | R:518 `"new": []` | | S:923 |
| tests/acceptance/test_drive_end_sweep.py:924 | R:774 exists filter | | S:924 |
| tests/acceptance/test_drive_end_sweep.py:935 | both rows: R:769 `transports.get(served_projects(boards)[0])`; both rows: served-only filter | the first served project even without a transport | S:940 (each row) |
| tests/acceptance/test_drive_end_sweep.py:940 | R:769 the first served project's transport, regardless | | S:940 |
| tests/acceptance/test_drive_end_sweep.py:944 | R:546 `cls in ("stop",)` (cap dropped from `urgent`) | cap held in the digest | S:956 (row cap) |
| claim S:944 | "a cap end posts in its own sweep": R:546 cap dropped from `urgent` | cap waits in the digest | S:956 (row cap) |
| claim S:944 | "an interrupted end posts in its own sweep": R:546 `return end.end == "ended" and end.cls in ("stop", "cap")` | interrupted waits in the digest | S:956 (row interrupted) |
| claim S:944 | "drops its held pause entry": R:693 `digest.drop(path)` becomes `pass` | | S:957 (both rows) |
| tests/acceptance/test_drive_end_sweep.py:949 | row cap: R:546 cap dropped; row interrupted: R:546 interrupted dropped | the class held, not posted | S:956 (each row) |
| tests/acceptance/test_drive_end_sweep.py:956 | R:546 cap dropped from `urgent` (the message list is `[]`) | | S:956 |
| tests/acceptance/test_drive_end_sweep.py:957 | R:693 `digest.drop(path)` becomes `pass` | | S:957 |

## Codegen, build, lint

- `codegen` and `build` are not set in REPO.md.
- `lint` at the tip exited 0: `py_compile`, `test_allow_coverage` (20 OK), `test_load_budget` (9 OK), `migration-check.py`.
- `git diff --stat origin/main` shows only the four ticket files. No tool-made changes needed reverting.
- No acceptance spec was left unrun.

## Invariant check

- **No owner answer is lost** (`bot/**`): upheld. This pass changes no production code, and the new test writes no board.

## Unverified assumptions added

None.

## Defects fixed

None.

## Out-of-scope findings

- `/tmp/implementer-ENG-333/` holds scratch files (`breaks.json`, `mutate.py`, `loop.sh`, `run-*.txt`) from an earlier run. I did not touch them, and this pass used `/tmp/implementer-ENG-333-15/`.

## Verdict
verdict: needs_review
tip: bb95bf0df0bf21fd3f6f0dd0cf16b5f2057d6350
