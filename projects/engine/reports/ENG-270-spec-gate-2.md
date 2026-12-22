# ENG-270 spec gate (round 2)

I read the code at `origin/main` (no Depends-on branch is unintegrated; ENG-264, 266 and 268 are all integrated). I made no scratch checkout. `ticket-lint --graph` reports no errors, only `sibling-overlap` warnings with ENG-267, 269, 271 and 282.

## Checked and fine
- **Grounded scope (item 1).** Every named file exists. A search of `origin/main` for `next.sh` and `design-ahead.sh` outside `migrations/` finds the ticket's whole site list. It finds none in `docs/`, `README.md`, `templates/`, `hooks/` or `bot/`.
- **Stale docs (item 11).** The list of stale docs matches what the search finds: `agents/tech-lead.md` (3 sites), `commands/manage.md`, `commands/upgrade.md`, `pipelines/milestone.md`, `references/manage/*.md`, and the docstrings in `scripts/next.py`, `design-ahead.py`, `open-pr.py`, `run-pass.py` and `verdict.py`. I found no stale doc the ticket misses.
- **Tests that depend on the change (item 2).** `tests/acceptance` has no assertion on a `next.sh:` or `design-ahead.sh:` stderr prefix, so the item 2 prefix edit breaks no existing test. The tests that name the wrappers all appear in item 3's tests bullet or item 4's message renames: `test_next*.py`, `test_design_ahead.py`, `test_drive_loop.py` (lines 513, 1988 and 2185 included), `test_merge.py`, `test_merge_message.py`, `test_automerge.py`, `test_control.py`, `test_run_pass.py`, `test_stale_body.py`, `test_allow_coverage.py`, `test_drive_end*.py`.
- **`script_cmd` (item 13).** `plugin.script_cmd` already prefers `<name>.py` when it exists. The criterion "`script_cmd("next")` returns the `.py` command" therefore holds in the end state, and the wrapper deletion is the change it checks.
- **Risk and invariants (items 4 and 10).** No `criticalPaths` entry applies: `scripts/drive-loop.sh` is not listed, and only message and call-line text changes. `standard` is right.
- **Open questions and contracts (items 3, 5 and 8).** There are none.
- **Rule exceptions (item 17).** The ticket adds none.

## Notes
- ENG-278 (stale-body port) does not depend on ENG-270, yet ENG-270 edits message text in `stale-body.sh`. Whichever lands second must carry the `next.py` wording. The edit is two lines, so I left it as a note and raised no gap. Adding `ENG-270` to ENG-278's Depends-on would remove the question.
- ENG-269, 271 and 307 share hub files (`commands/manage.md`, `commands/upgrade.md`, `drive-loop.sh`, `test_drive_loop.py`) with this ticket. The rebase agent resolves those conflicts, so I treated them as non-blocking.
- The "PR base commit" for `origin.commit` is only known when the PR opens. The implementer should record the merge-base SHA. This is fine as written.

## Spec gaps
- Scope item 4 (second bullet) and Acceptance criterion 4 - `scripts/drive-end.py` `NOT_RUN` already accepts both forms at the base (`next\.(?:sh|py) pick (wait|drained)`), and `tests/acceptance/test_drive_end.py` already has `.py` rows for `wait` and `drained`. So "`NOT_RUN` matches both" is not work, and "A test fails at the base for the `.py` form" is false. Any new `.py`-form row, including an empty-reason `wait ()` row or one in the bot-sweep path (`test_drive_end_sweep.py`), passes at the base and cannot fail. An implementer would invent a no-op edit or write a test that cannot fail. Fix: delete the `drive-end.py` `NOT_RUN` edit from Scope item 4; rewrite criterion 4 to require only that the existing `.py` rows keep passing and that the `next.sh` fixture lines stay as old-log fixtures; keep the instruction to grep scripts, bot and hook for other readers of the three drive-loop log lines. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
