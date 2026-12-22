# ENG-272 spec-gate report 4

Ticket: `projects/engine/tickets/ENG-272-port-state-version.md`, read against `origin/main`. No scratch checkout was made.

## Notes

- Lint printed only `sibling-overlap` warnings (ENG-302 to ENG-307, ENG-312; later M7 ports editing the same hub files, so rebase risk, not throwaway work) and the `review-only` warning on the prompt-text criterion, which a reviewer may confirm because prompts cannot be run.
- The gap from report 2 is closed: `test_python_allow_rules_migration.py` is now in Scope item 3.
- A search of `origin/main` for `state-version` finds `commands/init.md`, `commands/manage.md`, `commands/upgrade.md`, `references/manage/drive.md`, `scripts/allow.py`, `scripts/migration-check.sh`, `scripts/upgrade-plan.sh`, `tests/acceptance/modelcheck.py` and 10 tests. Every site is named in Scope or explained: `allow.py` and `modelcheck.py` hold names only, and each test file is listed.
- `INVARIANTS.md` `scripts/*state*.sh` stops matching `state-version.py`. The ticket puts it out of scope and has the report name it for the owner.
- Risk `standard` is right.

## Verdict
verdict: READY
