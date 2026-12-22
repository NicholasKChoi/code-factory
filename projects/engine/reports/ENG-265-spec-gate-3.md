# ENG-265 spec-gate report 3

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-265-script-resolver.md (risk high, base origin/main)

Checks run: `ticket-lint.py` gave no errors and one warning (review-only on the hook criterion, judged below). I read `bot/run.py`, `hooks/register.ts`, `scripts/run-pass.py`, `scripts/gate.py` and the `.sh` callers in every `scripts/*.py` at origin/main. I grepped `bot/` and `tests/` for `run.DRIVE` and `run.LOCK`. No scratch checkout was needed.

## Notes

- Scope's caller table matches the base. A grep of `scripts/*.py` and `bot/*.py` for quoted `*.sh` callees found no caller the table omits.
- The design's Contracts, Behavior rules and Defaults agree with the ticket: the table, `.py` wins, `abspath`, the printed `python3` or `bash` word, and both-form parsers.
- Risk `high` is right: the change alters `lock` launch in the bot and hook, and `lock.sh` is a `criticalPaths` entry whose callers change.
- `test_discord.py` runs only in CI, where `discord.py` is installed. The bot hotspot is therefore unproven locally. The ticket already asks the implementer's report to record this.

## Spec gaps

- Tests / Scope - the list of tests that move off `run.DRIVE`/`run.LOCK` is incomplete. `tests/acceptance/test_take_request.py:35` sets `run.DRIVE = drive` at module level, and Scope names only `bot/tests/test_discord.py` and `tests/acceptance/test_drive_end_sweep.py`. The criterion "any other test the change breaks changes only its setup" does not say whether this one is covered. An implementer who deletes `DRIVE`/`LOCK` breaks it. Also `test_discord.py:38` (`LOCK_SH`) and `:1001` (`mock.patch.object(run, "LOCK", ...)`) depend on the removed names. Fix: add `test_take_request.py` to the list of tests that move to the new seam, and say that the test files' use of `run.DRIVE`/`run.LOCK` all moves. [mechanical]
- Bot seam - "the scripts dir stays overridable by tests" names no seam. `test_plugin_cmd`, `test_take_request`, `test_drive_end_sweep` and the `test_discord` cases all need the same one, and each implementer guess differs. Fix: Scope names the override (for example a module-level scripts-dir variable in `bot/run.py` that `plugin_cmd` reads at each call), so the tests and the code agree. [mechanical]
- Criterion on the hook (item 2 and item 16, high risk) - "No test harness runs the hook; review reads this one criterion." The hook renews every manager lock lease, which is the thing that keeps `lock.sh` leases alive, and its `lock status` failure feeds the footer. A wrong `scriptCmd` (cached at load, wrong interpreter word, `.sh` chosen when the `.py` exists) silently lets leases lapse once a port lands, and no test fails. The Unverified assumption on `$.fs.exists` only lists the fake-able part. This is a high-risk hotspot with a reviewer-only criterion, and the warning stands. Fix: make the choice testable. Either extract `scriptCmd` into a small module taking the exists predicate, with a test in a runner the repo already runs, or move the decision into a tested script (a `plugin.py` CLI form that prints the resolved command, which the hook calls once, with the test on that code). State the failing case: with only the `.sh` present it returns `bash`, after a `.py` is added the next call returns `python3`, and the thrown error names the base name.
- run-pass error text - Scope says `Driver.script` takes a base name and run-pass's `"<name> exit N"` text stays byte-identical, and also says text is "written as explicit text at the call site and not built from the base name". Today `Driver.bash` passes `what=name` (`"lock.sh"`), and `sh()` derives the message from the argv basename when `what` is unset. With a base name the generic path yields `lock exit 1`, or `lock.py exit 1` for the argv basename once a `.py` exists. The sites at lines 754, 928, 1048 and 1243 are already literal strings, but the generic one is not. Fix: Scope states that `Driver.script` passes `what` as the base name plus the literal `.sh` for every callee in this ticket, and that `sh()`'s argv-basename fallback is not used for scripts. Add a criterion that a failing stub `lock` reports `lock.sh exit N` with the `.py` form present. [mechanical]
- Criterion 3 (call-site coverage) - the criterion says one row per caller file and callee base name, but the table lists callers by symbol. Several callers (`babysit.py`, `open-pr.py`, `gate.py` `merge` and `checks-evidence`) call the callee only to print a command string, so "the stub ran with the caller's arguments" cannot hold for them. Those rows are covered only by criterion 5. Fix: say that printing-only rows are proven by criterion 5, and state which rows run a stub. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 5 owner=0 mechanical=4
