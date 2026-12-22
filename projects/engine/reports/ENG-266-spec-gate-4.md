# ENG-266 spec gate (report 4)

Read at origin/main (ENG-265 integrated). `code-repo.sh` and `ticket-lint.py` printed no errors or warnings.

## The five earlier gaps

1. Files called before the start check: closed. Scope 1 adds a preflight before `code-repo.sh`, the `usage-cap.py` validation, the flock, and `acquire`. A miss there is a notifying stop (log with `stopped:`, exit 1, no lock, no request). `drive-end.py`'s existing `STOP` rule classifies that line as `stop`. Criterion 1 has one row per name except the loop's own file, which criterion 2 covers mid-run.
2. A missing `lock` cannot release: closed. Scope says a failed `release` does not stop the end path, and the lease lapses. Criterion 5 covers it and criterion 4 excludes it.
3. Restart `exec` with no failure branch: closed. The restart resolves its argv first, and on failure leaves a request and exits 1. Criterion 9 covers it.
4. Own-file check after `cd`: closed. Every path is under the absolute `plugin_root`. Criterion 10 covers a relative-path start.
5. Silent restart cycle: closed. A truly missing file at the preflight is a stop that pings the owner and leaves no request.

## Checks on the new text

- The base matches the ticket's claims. `set -euo pipefail` is at line 117, `plugin_root` is made absolute at line 134, `code-repo.sh` runs at line 133 before the locks, and the restart is `exec bash "${BASH_SOURCE[0]}"` after the `cd`. `leave_request` matches the lean no-downgrade behavior the criteria describe. `plugin.py exec` exits 127 with a message naming the script.
- Docs search: besides the Scope 5 sites (`drive-loop.sh` header, `drive-end.py` docstring, `bot/run.py` line 25, `docs/guide.md` lines 347 and 348), I found no stale doc. `references/manage/drive.md` and `commands/drive.md` only point at the header.
- Tests: `session_hooks` (line 1037), the `WATCH_LOCK_SH` tests (lines 581 and 625), and `driver_plugin` (line 1644, copies all of `scripts/`) are covered by Scope's rule for existing tests. `test_drive_end_sweep.py`, `test_take_request.py`, and `test_control.py` use stub loops or only the loop's name, so the change does not touch them.
- Hotspots, since risk is high: each has a failing-test criterion.
  - Failed `release` still writes the request: criterion 5.
  - Restart failure: criterion 9.
  - No downgrade of a full request: criterion 4.
  - Preflight takes no lock and leaves no request: criterion 1.
  - Per-session hooks: criterion 11.
  - Per-call lock resolution: criterion 7.
- No exception clause that adds to a rule stated elsewhere. Open questions: none. On merge: `none`. No overlap with other open tickets.

## Notes

- The preflight must test `plugin.py` before it asks `plugin.py` to resolve `lock` and the guards. This follows from Scope and is the implementer's call.
- The criterion 10 test needs a guard against restart recursion, because the restart runs the loop again.

## Verdict
verdict: READY
