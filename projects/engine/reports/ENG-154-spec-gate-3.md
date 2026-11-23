# ENG-154 spec gate (report 3)

**Verdict: NEEDS_SPEC** (one mechanical gap, in the docs hand-off to ENG-155)

Checked at `origin/main` (fetched). `ticket-lint.py --graph ... --spec` printed no errors and no warnings. Sibling tickets ENG-150..153, 155, 156 were read as contracts.

All seven gaps of report 2 are closed:
- Scope 4 and 5 log `agent:` lines, cost and a `session=driver` pass line on every driver exit, before any wait, retry, stop or fallback.
- The exit-10 `changed=` baseline has its own criterion.
- The past-epoch and missing `limit:` cases have criteria.
- Migration 011 is a tested `.sh` with an anchor chain and a whole-file comparison criterion.
- The `verdict.py` allow rule is ENG-151's. Its ticket has the allow.sh, upgrade.md and init.md scope (decision (g)).
- The `cap_hit` function name is gone from the criteria.
- The error-case `error=` content is stated (the reason, else the exit code or signal).

## Gaps

1. **Scope 9 / ENG-155 - one stale-doc site is assigned to ENG-155, but ENG-155 does not list it.** `mechanical`
   - ENG-154 Scope 9 hands `commands/manage.md` Mode `drive` ("`drive once` runs a single pass and returns; `drive-loop.sh` runs each pass that way", line ~1067 at base) to ENG-155.
   - ENG-155 Scope 7 covers only the Fresh-session loop, and Scope 6 only Mode `status`. Its criterion 193 names "Fresh-session loop and Mode `status`", not Mode `drive`.
   - Under `passDriver: script`, `drive-loop.sh` no longer runs each `run` pass as a `drive once` session, so that sentence is untrue. Each ticket would leave it to the other.
   - Fix: add the Mode `drive` sentence (manage.md, the `drive once ... drive-loop.sh runs each pass that way` text) to ENG-155 Scope 7's sites and to its criterion at line 193. Alternatively, fix it in ENG-154's Scope 9 and drop it from the hand-off list. No behavior decision is needed.

## Notes (non-blocking)

- Failure counter shared "with session passes" (Scope 5): the criteria test two driver failures in a row, not a driver failure followed by a failed fallback session. Both paths use the same `failed` variable, so it is cheap to add. A driver failure, then a successful pass, must reset it.
- A driver that exits 0 but prints `result: error`, or exits non-zero but prints `result: ok`: Scope 5 says the exit code decides. Consider one sentence confirming it so the implementer does not parse `result:`.
- Exit 10 with no `reason:` line: the non-pass line "naming the reason" has nothing to name. Say it falls back to the exit code, as for errors.
- Usage-limit test observation: with `CODE_FACTORY_DRIVE_LIMIT_WAIT` capping the wait, an hour and a day look the same. A fake `sleep` on PATH that records its argument, with the cap set above 3720, distinguishes zero, an hour (about 3720 with the +120 margin) and a day. The ticket leaves the choice to the implementer, which is fine.
- ENG-155 edits the same permission lists after this ticket, and ENG-151 before it. Expect rebases, not conflicts of intent.
- Checked and fine:
  - the `drive-loop.sh` pass-loop seams quoted (`run_claude`, `limit_reset`, `add_cost`, `fingerprint`, the `before` taken per pass before `next.sh`, the `rerun` marker, `failed` and `limit_waits`);
  - the `summarize` pass-line form;
  - `$factory` exists at loop line 79;
  - the `migrations/010-question-bot-mode.sh` shape;
  - `test_task_clones_migration.py`'s `stateVersion` equals highest migration pin;
  - `test_upgrade_auto_migration.py` as the listing-test precedent;
  - risk `high` and the item-16 hotspots (exit-10 baseline, limit wait, failed pass, lock fd, env flags, migration rewrite, `changed=` source) each have a failing-test criterion;
  - Unverified assumptions `none` is right: the stub stands in for ENG-152's own tested CLI;
  - decision (j) stdlib-only holds;
  - no item-17 exception clause is added;
  - no open ticket replaces the code edited.
