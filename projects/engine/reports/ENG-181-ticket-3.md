# ENG-181 ticket (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-181-requirechecks-unrun-workflow.md
Base read: origin/main 7992c246c2b59631c9cc89128da1e7709697f17f.

## Summary

ENG-181, "autoMerge.requiredChecks: a configured check that never ran does not qualify a head". It is a Bug, component scripts, Risk high, about 220 business-logic lines, with no dependencies. I folded in all 7 spec-gate-2 gaps. The biggest change is the design. The ticket no longer passes the list as `--require` arguments built in prose. Instead:
- A new `scripts/required-checks.sh <factory-dir>` is the only parser of `autoMerge.requiredChecks`. Scope names the accepted syntax: a flow list, a block list, quoted names and comments. A malformed value, or a missing REPO.md, gets a config exit, so the gate fails closed.
- `ci-wait.sh` requires `--factory` and takes an optional `--bound`. Options come after the positionals, and the first `--` argument ends the positionals.
- `checks-evidence.sh` works out the factory dir from the project dir, so its command line stays the same.
- `run-pass.py` passes `--factory`. On a config exit it adds an item that is not a babysitter item.
- The manage.md prose now passes only fixed arguments. The interactive babysit background wait gets `--bound 3600`, the driver's existing CI timeout default.

Other changes:
- The bucket rule is stated. A required name qualifies only when it has at least one matching entry and every one is `pass`. `pending` and absent keep polling, while `fail`, `cancel` and `skipping` fail it. A name matches an entry's `name` or `workflow` exactly (this repo's CI workflow is `CI` and its job is `check`).
- The migration number is no longer fixed. It is "the next number above the highest in `migrations/`", re-checked at every rebase, with `stateVersion` equal to it. The criterion matches ENG-180's.
- The existing-tests rule now covers the `stateVersion` and pending-list pin in `test_pass_driver_migration.py`, and the `test_checks_evidence.py` setup, which needs a REPO.md.
- The `run-pass.py` docstring is in Scope.
- Decline classes are kept as they are: an absent required check maps to `checks-pending` and a config exit to `checks-failed`, so `merge.sh` `CLASSES` does not change.
- Unverified assumptions now cover `--json` and `bucket` availability, `--json` output when gh exits non-zero, a head with no checks, and duplicate re-run entries.

Criteria: there are 14. Each gap has a criterion backed by a test: the never-ran regression, one row per bucket plus duplicates, exact name and workflow match, several names, every parse form, config exit with no `gh` call, usage and argument position, the bound, unchanged behavior with an empty list, the GREEN shortcut skip, `run-pass.py` arguments and the config item, the migration and `stateVersion`, and doc wording.

## Diagrams

I updated the component flowchart. It now shows REPO.md, `required-checks.sh`, `checks-evidence.sh`, `ci-wait.sh`, GitHub, and the manage.md and run-pass.py callers.

## Open questions

none

## Overlap

ENG-180 also adds a migration and bumps `stateVersion`. The migration number is resolved when this ticket is implemented, as above. Neither ticket depends on the other.

## Lint

ticket-lint.py with `--spec` against origin/main exits 0 with no errors or warnings. The first run reported the new `required-checks.sh` as missing at the base on the `checks-evidence.sh` Scope line. I fixed it by marking it "new" on that line. Self-check items 1 to 15 and 17 are skipped because the ticket is high risk, so spec-gate runs them.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-181-requirechecks-unrun-workflow.md
risk: high
questions: 0
