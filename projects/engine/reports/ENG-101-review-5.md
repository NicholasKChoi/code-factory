# ENG-101 review 5

- Branch eng-101-control-py-status, tip 4e83188c1eef958a52150114e62cc30a33cc7469, base origin/main. This was a full re-review after Rework 1 (review-3 bounced it). I read the whole branch diff, not only the delta.
- Verdict: **APPROVE**

## Rework 1 required fixes

1. `tests/acceptance/test_control.py:461-464`: landed. The test sets the mtime of `drive-20261118-1000.md` to 1000 with `os.utime`. It then asserts that the log with the largest mtime is not that file, and only after that asserts the Last drive line. Consider the mutation that sorts by `os.path.getmtime` at `control.py:228`. It would pick the 0900 log or the 2300 log, whichever has the larger mtime (if they tie, listdir order decides). Either way it prints a different `Last drive:` line, so the `assertEqual` fails. The implementer's mutation record agrees: it failed with the 09:00 log. The test can fail.
2. `scripts/control.py:23`: landed verbatim. The kept facts are still there: drive exits 1 when lock.sh status fails, and file or drive exit 1 when a write raises OSError. Checked against the code:
   - `lock_holder` raises `Failed` at control.py:75 and :79.
   - `write_request` raises at :95, and `intake.add` raises at :127.
   - The PROJECT.md read raises at :135.
   - `main` maps every `Failed` to exit 1 at :313-315.

The delta touches nothing else.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Tasks order, unknown status last, zero counts left out, Ready in graph order, empty graph gives `none`: **pass**. The test uses unsorted input with `zeta` and `alpha` and checks the full line with assertEqual.
2. Manager line is `none running` or the holder summary, compared with lock.sh's HELD text: **pass**. Both the interactive and the drive subtests compare it with `held_summary()`.
3. Board: **pass**. Covered: counts, `; blocks` shown or left out, queued plus answered counts as answered, `Board: none`, the 10-line cap with `… and 2 more`, and the cut at 100 characters (`q`*99 + `…`).
4. Last drive: **pass**. The mtime ordering is now ruled out (fix 1). Also covered: the `stopped:` reason, the cap line, the last stopped line winning, `drained`, cost `-`, `skipped` and `hit the usage limit` lines not counted, no `reports/`, and an empty `reports/`.
5. Trim: **pass**. Items drop one at a time before any Ready id, the dropped counts are checked, and every call asserts stdout is at most 1900. The last-resort cut has its own test.
6. Section failure: **pass**. Tasks, Ready, and Board print unavailable with chmod 000, and the test skips as root. A lock.sh failure gives Manager unavailable with exit 0, and `drive` exits 1 under the same condition.
7. Read-only: **pass**. The sha1 of every file under `s.factory` and `XDG_STATE_HOME` is equal before and after, with and without a held lock. `lock.sh status` runs before the hashes are taken, and the held lock is unchanged afterward.
8. Symlink heading, exit 2 for not a project dir, exit 2 for an extra argument, file and drive unchanged: **pass**. The file case and the no-TASK-GRAPH.md case go through the shared pre-dispatch check (control.py:302-304), which InputTest covers.
9. Repeat gives identical output: **pass**.
10. lint, unit, acceptance: lint **pass**. I ran `commands.lint` in the scratch checkout: exit 0, no output, so shellcheck ran clean. unit and acceptance are **unverified** by me, because the review gate does not run them. The implementer records 33 passing in test_control.py and unit OK.
11. No INVARIANTS.md regressions: **pass**.

## Pre-existing test edits

Only one: the InputTest usage row `("status", ("status",))` became `("status with an argument", ("status", "now"))`. The ticket's rule for existing tests allows it. No other pre-existing assertion changed.

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. `status` makes no `gh` call. It runs only `lock.sh status`, `graph.sh list status`, a read of QUESTIONS.md through `board.parse`, and a listdir and read of `reports/`.
- Other invariants: their paths are not touched. The only mentions of control.py outside the script are `allow.sh:61` and the docstring at `bot/intake.py:4`, and neither changes.

## Spec checklist

- **Contracts**: every line form and the TASK_ORDER list match `design/M2.md` Status format. The ticket refines the outcome rule (strip `: `, keep the cap line's text), and the code follows the ticket. `holder_summary` and `lock_holder` are reused.
- **Scope**: there is no bot, lock.sh, graph.sh, board.py, or drive-loop.sh change. No constant is invented.
- **Naming**: no issues.

## Bot reconciliation

Skipped: REPO.md has no `reviewBot` block.

## UI inspection

Not run: `commands.preview` is empty, and the change has no browser UI.

## Non-blocking notes (carried from review-3, still apply)

- `test_not_a_project_dir_exits_2` repeats one row of InputTest's not-a-project table. Adding `("status",)` to that table would cover all three cases for status.
- No test has a `reports/` that holds only non-`drive-*` files, so dropping the `DRIVE_LOG` filter is not caught.
- The trim keeps stdout, including its newline, at 1900 characters or fewer. That is one character stricter than the ticket and matches `fit`.

## Checklist (REPO.md Review checklist)

- **Every diff**: no REPO.md field change, and no migration is needed. The CHANGELOG `## Unreleased` entry matches the whole branch diff.
- **Scripts**:
  - The usage header matches argparse, and the exit-code lines match the code paths.
  - The script runs no git commands and has no destructive step.
- Engine prompts, Bot, and Hook sections: not touched.

## Coverage

- **Reviewed**: the whole branch diff (`scripts/control.py`, `tests/acceptance/test_control.py`, `CHANGELOG.md`), the rest of control.py (file, drive, main), and design M2 Status format and exit codes.
- **Not available**: LSP.
- **Not run**: the unit and acceptance suites (review gate rule).
