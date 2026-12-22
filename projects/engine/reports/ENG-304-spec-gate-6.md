# ENG-304 spec-gate report (re-spec 2)

Read at `origin/main` after `git fetch`. `code-repo.sh` printed `/home/choin/git/code-factory`. `ticket-lint.py` reported no errors, only `sibling-overlap` warnings. Each is a one-line edit to a hub file or a distinct line in `test_allow_coverage.py`, so the rebase agent resolves them. I made no scratch checkout and judged from file reads.

## Notes

- The one gap from spec-gate-4 is closed. Scope item 2 states the two docstring name changes, and the docstring criterion forbids `pull-main.sh` and `code-repo.sh`.
- Grounded at the base:
  - `scripts/pull-main.sh` matches the ticket. Its guards, messages, marker list, and 60 s fetch bound are as described, and its header says "anything code-repo.sh accepts".
  - The only mentions of the name outside the script are `commands/manage.md:669`, `commands/upgrade.md:68`, `tests/acceptance/test_allow_coverage.py:157`, and `tests/acceptance/test_pull_main.py` (`SCRIPT`).
  - `scripts/allow.py:61` and `modelcheck.py:29` need no edit.
  - `test_drive_loop.py:60` has a comment that does not name the `.sh` file.
- Risk `standard` is right. Items 12, 15, 16 and 17 are clean.

## Verdict
verdict: READY
