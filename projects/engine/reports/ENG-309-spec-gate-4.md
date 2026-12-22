# ENG-309 spec-gate report (4)

Read at origin/main (fetched). `ticket-lint.py` printed no errors and two warnings:
- `sibling-overlap` with ENG-312: it edits only the guide's "Where state lives" section. ENG-309 edits the flow node, the by-hand line, and the Lean bullet. Parallel work is fine, and only a text conflict at merge is possible.
- `loc` 700: the estimate says why it is one unit (one state machine) and stays under 800. Accepted.

Both gaps from spec-gate-2 are fixed by re-spec 1: the stream-json, usage-limit, and `plugin list` shapes are now in Unverified assumptions, and the restart criterion pins the manager-lock release before the exec with a mutation.

## Checks
- Grounded scope: `bot/intake.py` `drive_request_path`, `drive-loop.sh` messages (`unknown option`, `no free log name`, `could not write the drive request`), `limit_reset` with its two greps, the `-E 75` discovery flock, `WATCH_LOOP`, `FROZEN_DATE`, `SLEEP_SHIM`, `WRITE_SHIM`, and `LIMIT_TEXT` all exist at the base as quoted.
- Doc search: every file at origin/main that names `drive-loop.sh` outside `migrations/` is covered by Scope item 4's rule. That covers the prompts, the guide, `templates/PROJECT.md`, the bot docstrings, `control.py`, `next.py`, `usage-cap.py`, the `agent-*` and `lock` headers (their own ports), and the five tests it names. `templates/REPO.md` names `drive-loop` without `.sh`, so it needs no change.
- Tests that depend on the change: `test_modelcheck.py:198` (the `scripts/*.sh` listing) is covered by criterion 2. `test_plugin_callers.py:317` is named. Nothing else found.
- Risk is `high`, which is right. Hotspots (flock and manager lock at the request write, lock release before exec, signal release, lean never replacing a full request, the plugin-updated end, the second-failure retry rule, and the usage-limit rollover) each have a test or a named mutation.
- Items 14, 15, and 17 raise no gap. Item 12 is not applicable. Depends-on tickets are listed, and several are not yet integrated, so ordering holds.

## Notes
- The renewer is required to stop before the manager lock is released, but no criterion pins that order. The harm is small because `lock renew` only extends a lock the owner still holds, so a late renew after release does nothing. A row could still assert that no renew call reaches the lock script after the release.
- `test_modelcheck.py:198` is handled by criterion 2. The implementer should confirm it reads an empty `.sh` list.

## Verdict
verdict: READY
