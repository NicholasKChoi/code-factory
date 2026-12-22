# ENG-268 spec-gate report 4

Ticket: `tickets/ENG-268-migration-020.md` (Feature, high, M7, re-specced). Base `origin/main` (highest migration 019, `stateVersion: 19`). ENG-267 is still `spec_ready` with no branch, so I read its ticket for `allow.py`'s end state and the base `allow.sh` and `plugin.py` for the rest.

ticket-lint: no errors. Two warnings:
- `sibling-overlap` with ENG-307: ENG-307 is the drive-loop model and this ticket is a migration, so they share no file and can run in parallel.
- `review-only` on the `upgrade.md` and `manage.md` criterion: it is on prompt text, so reviewer confirmation is allowed. It also names `test_load_budget.py` and `test_allow_coverage.py`.

## Checked

- **Grounded scope.**
  - `scripts/plugin.py` at the base has `script_cmd`, `printed`, and `RENAMES`, and `script_cmd` raises `FileNotFoundError` as the ticket says.
  - `scripts/code-repo.sh` exists. `allow.py` and `migrations/020-*` are new and the ticket says so.
  - `upgrade.md` step 2 (`.sh` and `.md` branches) and "Writing a migration" exist, and `manage.md:137` has "a denied `.sh` migration's file".
- **Previous gaps closed.**
  - The unwritable check now includes a non-directory ancestor, so a root test run cannot bypass it.
  - A failed write past the check exits `3`.
  - Unreadable files run first, so nothing is written anywhere when one fails.
  - The line is quoted with `plugin.printed` and `shlex.quote`, and a missing script exits `1`.
  - Criteria 6 to 12 pin each of these with a named mutation.
- **Docs (item 11).**
  - My grep of `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `README.md`, `templates/`, and `scripts/` finds only the sites the ticket names: `upgrade.md` step 2, `upgrade.md` "Writing a migration", and `manage.md:137`.
  - `.github/workflows/ci.yml` lint of `migrations/*.sh` is named out of scope.
- **Existing tests (item 2).** `test_upgrade_plan.py` and `test_state_version.py` write their own `stateVersion`. `test_migration_check.py` builds its own migrations dir. Nothing pins `stateVersion` 19 or a migration list.
- **Invariants and contracts.**
  - The ticket's `allow` use matches ENG-267: both flags and `--print`, `<file>.tmp` plus `os.replace`, and a non-zero exit before any write on invalid JSON.
  - Base `allow.sh` is where `--print` is defined as listing every rule whether or not a file holds it. The plan step depends on that.
- **Size.** 140 LOC, under the cap.
- **Risk.** `high` is correct: it writes the owner's settings files.
- **Hotspots (item 16).** Each has a test that fails when the logic breaks:
  - No write when any pending file is unwritable: criteria 6 and 7.
  - Unreadable files run first: criterion 11.
  - Check ordering (missing rules before writability): criterion 10.
  - File selection and flag inference per file: criteria 2 and 3.
  - Group table against `allow --print`: criterion 4.
  - Partial-write convergence: criterion 8.
  - Idempotence: criterion 5.
- **Rule exceptions (item 17).** The ticket adds no exception to a rule stated elsewhere.
- **No throwaway work (item 14).** ENG-269 to ENG-276 depend on this ticket and do not replace it.

## Notes

- ENG-267's contract prose says `--print` "prints exactly the rules the run would add". The base header, which ENG-267 carries over, says every rule whether or not held. This ticket's plan step needs the second reading. ENG-267's criterion 3 ("`--print` equals the list a normal run adds") could be read as the first reading. The implementer should follow the base header, and the model-checker rows in ENG-267 should keep that meaning.
- Base `allow.sh` raises an `AttributeError` traceback, not a message, on a wrong-typed `permissions` or `permissions.allow`. Criterion 11 only needs a non-zero exit and "allow's message on stderr", and a traceback satisfies both. A clean message there is ENG-267's concern.
- A drive pass has no allow rule for a migration call. The ticket states that the denied-call fallback applies there, as for any `.sh` migration.

## Verdict
verdict: READY
