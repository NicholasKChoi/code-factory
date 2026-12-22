# ENG-272 spec-gate report 2

Ticket: `projects/engine/tickets/ENG-272-port-state-version.md`, read against `origin/main`. No scratch checkout was made.

## Notes

- Lint printed only `sibling-overlap` warnings and the `review-only` warning on the prompt-text criterion.
  - The review-only criterion is on prompts and docs, which no test can run, so a reviewer may confirm it.
  - ENG-299 to ENG-307 name the same hub files (`commands/manage.md`, `commands/upgrade.md`, `references/manage/drive.md`, `README.md`). Those are later M7 ports and the edits are small, so they are rebase risk, not throwaway work.
- I checked the quoted base behavior against `scripts/state-version.sh`, `scripts/upgrade-plan.sh` lines 5, 6, 15, 28 and 32, and the `manage.md`, `upgrade.md`, `init.md` and `drive.md` lines. All match.
- I did not check the `allow.py` claim by running it: the `BASE` table has `("state-version", " *")`, and the ticket's reading of how it is emitted agrees with that.
- `tests/acceptance/modelcheck.py:30` lists `state-version` among the known script names. That is a name, not a path, so it needs no edit.
- INVARIANTS.md glob `scripts/*state*.sh` stops matching `state-version.py`. The ticket already puts that out of scope and has the report name it for the owner.
- Risk `standard` is right. `state-version` is not in `criticalPaths` and no `strongModelTriggers` entry applies.

## Spec gaps

- Scope item 3, Tests that run the script - the search of `tests/` finds `tests/acceptance/test_python_allow_rules_migration.py` (the `Headers` test, `self.s.run("scripts/state-version.sh", ...)` around line 372). The ticket's example list leaves it out, so an implementer who relies on the list misses it, and after the `.sh` is deleted that test fails. Fix: add `test_python_allow_rules_migration.py` to the Scope item 3 examples. Its call switches to `state-version.py` and runs under `sys.executable` (or through `Scratch.run`). The `Headers` assertions that it is listed as `required` stay the same. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
