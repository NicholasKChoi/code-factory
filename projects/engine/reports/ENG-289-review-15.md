# ENG-289 review 15 (delta)

- Ticket: `tickets/ENG-289-port-lock.md` (Port lock.sh to lock.py), Type Feature, risk high.
- Branch `eng-289-port-lock`, tip `82e191a02d5dc439b221cf3878ea9404f2e452c5`.
- Delta mode against review 13's REQUEST_CHANGES tip `9ba79e6f0cc2d4b37f1582861b3dde77eafcbb10`. The delta is one commit (`82e191a`, "test: Assert the lock.py name in design-ahead and bot lock-read failures"). It touches only `tests/acceptance/test_design_ahead.py` and `bot/tests/test_discord.py`. I checked it against review 13's two Required fixes (Rework 1) and looked for new defects in it.
- Scratch: `worktrees/review-eng-289-port-lock`, now removed.

## Blocking findings

None.

## Required fixes from review 13

1. `scripts/design-ahead.py:194`, landed. The new test is `AdoptTest.test_a_failed_lane_lock_read_exits_1_naming_lock_py` (`test_design_ahead.py:129-136`).
   - It records `M2` with `self.ok("record", "M2", "1 design")`, so `adopt` gets past the `lane_record` early return (`design-ahead.py:203-206`) and reaches `lane_holder`.
   - It then runs `adopt M2` with `XDG_STATE_HOME` under a regular file, the same setup as `test_control.py:196-202`.
   - It asserts exit 1 (`:135`) and stderr containing `lock.py status failed` (`:136`). The only code that prints that text is the `Failure` at `design-ahead.py:194`, so the assertion pins the path under test.
   - The implementer records the break `"lock.py status failed: %s"` -> `"lock.sh status failed: %s"` failing on `:136`.
2. `bot/run.py:218` and `:226`, landed. `test_a_failed_lock_read_does_not_hold_the_request_back` now does three things:
   - binds `assertLogs(...) as logs` (`test_discord.py:1084-1085`);
   - adds a `logged` column: `lock.py status failed for ` for the three status rows, and `lock.py yield-requested failed for ` for the `yield-requested exits 2` row;
   - asserts `any(logged in line for line in logs.output)` (`:1088`).

   In the status rows `yield_rc` is 3, so no yield warning can stand in for the status warning. In the yield row the status stub prints nothing with exit 0, so no status warning can stand in for the yield warning. Each row can therefore fail only on its own message. The implementer records both base-spelling breaks failing at `:1088`, run with discord.py 2.4.0 installed (163 bot tests OK, the edited case not skipped). No existing assertion changed; the edit is covered by Rework 1 item 2.

## Acceptance criteria

Only criterion 83 was open after review 13. The rest stand as review 13 recorded them, since the delta changes no code.

| # | criterion | verdict | evidence |
|---|---|---|---|
| 74-82, 84-89 | as in review 13 | pass | The delta is test-only and touches no line those verdicts rest on. |
| 83 | failed-lock messages name `lock.py`, each asserted by the test of the script that prints it; readers accept both spellings | pass | Asserted now for design-ahead (`test_design_ahead.py:136`) and for the bot's status and yield warnings (`test_discord.py:1088`). Control, drive-end, and upgrade-plan were already asserted (review 13). |

## Invariants touched

The delta changes only two test files. No prompt, script, bot runtime code, state format, or gh call changed. All five ticket invariants still hold as review 13 found them.

## Contract checks

- Mutation record: `mutation-items.sh check <task checkout> origin/main implementer-7.md implementer-12.md implementer-14.md` exited 0 and printed no item lines. Its only output was the skip of `models/lock.json`, whose criterion-74 breaks are listed separately. The newest report's hash is current.
- Claim rows checked by reading, for `test_design_ahead.py:129`:
  - "a failed lane lock read": the break `holder = None` fails `:135`.
  - "exits 1": the break that returns `None` on a failed read fails `:135`.
  - "naming lock_py": the `.sh` spelling fails `:136`.

  Each failing line is the assertion that checks its claim. The `test_discord.py:1085` row fails at the `with` on `:1084`, which is the `assertLogs` check itself ("no logs of level WARNING"), not a setup error.
- Stated choice: the rejected alternative, the base's `.sh` spelling, is a break in each new item.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section does not apply.

## Non-blocking notes

- Review 13's notes still apply, unchanged.

## Coverage

- Read: the full `git diff 9ba79e6..82e191a`; `design-ahead.py:186-215` (`lane_holder`, `adopt`); `bot/run.py:205-229`; the `DesignAheadCase` helpers (`test_design_ahead.py:19-50`); `test_control.py:190-202`.
- Conventions: the backslash-continued `with` and the `assertLogs(...) as logs` / `logs.output` use match `test_discord.py:988` and `:1390-1393`. The new design-ahead case follows the `test_control.py:196` blocker pattern and the file's `self.da(..., env=...)` helper.
- `commands.lint` in full: rc 0 (allow coverage OK, load budget 8 OK, migration-check OK).
- Not run, by rule: acceptance and bot tests.
- UI inspection: not run. `commands.preview` is empty and the delta has no UI.
- Process note: the scratch was removed before this report was written. Nothing in the report depends on it.

## Verdict
verdict: APPROVE
tip: 82e191a02d5dc439b221cf3878ea9404f2e452c5
