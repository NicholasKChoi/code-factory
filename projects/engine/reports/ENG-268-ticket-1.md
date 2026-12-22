# ENG-268 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-268-migration-020.md`

## Summary

Feature, component migrations, M7, risk high, about 110 LOC, Depends on ENG-267. It adds `migrations/020-python-allow-rules.py`, a `.py` branch in `commands/upgrade.md` step 2 and "Writing a migration", extension-neutral wording in `commands/manage.md` Fallback, and the stateVersion bump in `templates/REPO.md`. Criteria cover:
- settings-file selection under the owner's Q3 answer;
- per-file flag inference, including a rule for a `.sh` that no longer exists;
- agreement of the migration's group table with `allow`;
- idempotence;
- exit 3 with `normal-shell:` lines and no write;
- the exit-3 round trip (a rerun with read-only files and every rule present exits 0);
- an unresolvable code repo and unparsable JSON exiting non-zero (Q10);
- `state-version` and `upgrade-plan` reading the `#` header lines.

Diagram: a flowchart (crosses components). No open questions. Scratch checkout: none made, since file reads at `origin/main` were enough.

## Choices the ticket makes beyond the design

- **Exit-3 round trip.** After the owner runs the printed command, the rerun of 020 has read-only files that already hold every rule. The ticket therefore says a file with no missing rule needs no write access. Without that, the sandbox rerun would exit 3 forever.
- **Several selected files.** The ticket prints one `normal-shell:` line per file that needs a write, each with `--user` only for the user file. It writes nothing to any file when any needs a normal shell.
- **Unparsable settings file.** A present file that is not valid JSON counts as holding a rule, so `allow` runs on it and fails (the design's "upgrade stops" row). The side effect is that an unparsable user file also stops the upgrade.
- **Migration output.** The migration prints nothing on success (design), so `allow`'s stdout is not echoed.
- **Group table.** The migration keeps its own group table for inference. A test compares it with `allow.py --print` per flag so the two cannot drift.
- **Migration number.** 020 is the next number now; the implementer takes the next free one, per LESSONS.

## Sibling overlap and lint

`ticket-lint` exits 0 with these warnings:
- **sibling-overlap with ENG-282** (`README.md`, `origin/main`, `templates/REPO.md`): these are generic mentions in ENG-282's text. ENG-282 is a test-only checkout model, so no shared section exists and the two can run in parallel.
- **review-only criterion on prompt text**: the criterion about the `upgrade.md` and `manage.md` prose has no test to run. This is the allowed form for text.

ENG-267's Scope also edits `commands/upgrade.md` and `commands/manage.md`, in other sections. ENG-268 depends on ENG-267, so that is serialized.

## Gaps found for other tickets (not written into this ticket)

- **Row AR (CI lint).** The planned `py_compile` over `bot/ scripts/ tests/acceptance/` leaves out `migrations/*.py`. 020 is the first `.py` migration, so AR should add it. This ticket's own test runs the migration, so a syntax error would still fail.
- **Row AG (migration-check).** `migration-check.sh` takes any extension already. AG's ">019 is not .sh" rule edits the same "Writing a migration" paragraph this ticket edits, and AG waits on ENG-268 through the base set. The ticket tells the implementer not to add that rule.

Self-check: no `low` ticket, so spec-gate runs the item list. The pre-lint searches covered the docs that say migrations are `.sh` or `.md` (`upgrade.md` step 2 and "Writing a migration", `manage.md` Fallback). They also covered tests that pin stateVersion: `test_pass_driver_migration.py` and `test_task_clones_migration.py` assert equality with the highest migration, which stays true after the bump.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-268-migration-020.md
risk: high
questions: 0
