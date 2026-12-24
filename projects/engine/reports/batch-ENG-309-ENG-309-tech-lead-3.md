# Tech-lead: batch ENG-309-ENG-309

## Decision

No blockers and no untested hotspots, so I opened the draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/405 (base `main`), new, head b3c9e21ddc2cc6d1495711328ad4f59df9e8e3ea

### Merge risk
**high** - replaces the core control loop that holds the project flock and manager lock for hours and decides when an owner answer starts another pass, with new signal handling and a renewer thread in place of a background process; anyone starting `scripts/drive-loop.sh` by path must switch to `python3 scripts/drive-loop.py`.

### Review focus
- [`scripts/drive-loop.py:1248-1286`](https://github.com/NicholasKChoi/code-factory/pull/405/files#diff-b7cde5bb1959cc41615a76c625c42b91db5a6e50e65e6429ac49de2ff8594317R1248-R1286) - if the exec or the drive request runs before the manager-lock release, or with the flock still open, the restarted loop finds its own lock held and the queued answer is dropped as already routed - check that `release` and `close_flock` come before both `leave_request` and `os.execvp`, and that a failed release on a plugin-updated end waits the lease out - pinned by [`tests/acceptance/test_drive_loop_port.py`: RestartTest.test_restart](https://github.com/NicholasKChoi/code-factory/pull/405/files#diff-9580235280ffd7f3779da4a2a77103e3cdcde396d521a7e3fcd2ce2f2fb46109R341-R365) and [`tests/acceptance/test_drive_loop.py`: test_a_yield_stop_leaves_a_request_after_releasing_its_locks](https://github.com/NicholasKChoi/code-factory/pull/405/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR442-R458)
- [`scripts/drive-loop.py:1289-1315`](https://github.com/NicholasKChoi/code-factory/pull/405/files#diff-b7cde5bb1959cc41615a76c625c42b91db5a6e50e65e6429ac49de2ff8594317R1289-R1315) - a signal that is not converted into `Signalled`, or a release skipped on the signal path, leaves a stale manager lease that blocks every manager on the project until it lapses - check the handler install for SIGTERM, SIGHUP, and SIGINT and that `release_on_exit` runs before the re-raise - pinned by [`tests/acceptance/test_drive_loop_port.py`: SignalTest.test_each_signal_during_a_session](https://github.com/NicholasKChoi/code-factory/pull/405/files#diff-9580235280ffd7f3779da4a2a77103e3cdcde396d521a7e3fcd2ce2f2fb46109R152-R158)
- [`scripts/drive-loop.py:798-837`](https://github.com/NicholasKChoi/code-factory/pull/405/files#diff-b7cde5bb1959cc41615a76c625c42b91db5a6e50e65e6429ac49de2ff8594317R798-R837) - a flock that is not flock(2) on `drive-<key>.lock` would let a `.sh` loop still running at merge and a new `.py` loop both drive one project - check the lock path and the `--from-answer` rerun-marker branch - pinned by [`tests/acceptance/test_drive_loop_port.py`: MixedRunTest.test_each_form_refuses_while_the_other_holds_the_flock](https://github.com/NicholasKChoi/code-factory/pull/405/files#diff-9580235280ffd7f3779da4a2a77103e3cdcde396d521a7e3fcd2ce2f2fb46109R115-R135)

## What I reviewed

- Range: `998df6f3..b3c9e21d`, 8 commits. The bottom base equals `origin/main`'s tip, so the branch is current with main.
- 30 files: +2056/-1093 in all. Without tests and the deleted `.sh`: +1352/-33. Almost all of that is `scripts/drive-loop.py` (1319 lines); the rest are one-line name changes in `bot/`, `commands/`, `references/`, `pipelines/`, `docs/`, `templates/`, script docstrings, and the model's `origin.commit`.
- I read all of `scripts/drive-loop.py`, every non-test hunk, and the new `test_drive_loop_port.py` cases behind each Review focus entry.
- Invariants checked:
  - No owner answer is lost: state file keys match `bot/intake.drive_request_path`, and the rerun marker survives to the exec.
  - Merging stays gated: no `gh` call.
  - Rules agree across agents: no `drive-loop.sh` mention is left outside migrations and one intentional `.sh` fallback stub in `bot/tests/test_discord.py:470`.
  - Plugin paths stay portable: no new absolute paths.
  - State upgrades are never skipped: no field, format, or layout change.
- Irreversibility: deleting the `.sh` is undone by a revert. Every base reader moved in this diff: `bot/run.py` resolves the loop through `plugin.script_cmd`, which prefers the `.py`. A `.sh` loop still running at merge ends through its own plugin-updated check and leaves a drive request.
- criticalPaths: `scripts/lock.py` changed in its docstring only.

## Non-blocking notes

- A SIGTERM or SIGHUP during a session ends the loop and releases its lock, but leaves the `claude` child running, as the docstring of `child()` says. `SignalTest` pins the same lock outcome for the archived `.sh`. Whether an orphaned session should be killed with the loop is a possible follow-up; this PR does not change that behavior.
- I wrote the Preview checks from the ticket's Unverified assumptions. This repo has no preview deploy, so they are manual checks on a real drive.

## Verdict
verdict: OPENED
pr: ENG-309 405 b3c9e21ddc2cc6d1495711328ad4f59df9e8e3ea new
