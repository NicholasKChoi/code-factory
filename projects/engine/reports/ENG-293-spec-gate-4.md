# ENG-293 spec-gate 4

Checked against `origin/main`. Depends-on tickets not yet integrated are taken as the ticket states them.

## Notes

- The gap from spec-gate-2 is closed. `ticket-lint` prints no error, and its only warnings are `sibling-overlap` ones, which spec-gate-2 judged to be textual merge overlaps on different lines.
- A repeat search of the whole tree except `migrations/` finds every `discovery.sh` site covered by Scope: `agents/discovery.md:75`, `commands/manage.md:731`, `commands/upgrade.md:58`, `pipelines/discovery.md`, `scripts/drive-loop.sh` (63, 66, 156, 670, 674), `scripts/next.py:67-68`, `tests/acceptance/test_discovery.py` and `test_drive_loop.py`. The `test_allow_coverage.py:154-155` hits are synthetic linter input and stay, as Scope says.
- The model must run `discovery.sh` against a state dir that is a git clone, because `code-repo.sh` exits 128 outside a repo until ENG-269 lands. Scope leaves this to the implementer, which is acceptable.
- Risk `standard` holds: no `criticalPaths` entry applies. No exception clause against a rule stated elsewhere is added, so items 16 and 17 do not apply.

## Verdict
verdict: READY
