# ENG-181 spec gate (round 4)

Base: origin/main. ticket-lint exited 0, no errors or warnings. Re-checked every gap in `reports/ENG-181-spec-gate-2.md` against the current ticket.

## Prior gaps

- Migration number: closed. Scope numbers it at the implementer's base and says to renumber on rebase over ENG-180. No literal number appears anywhere.
- Tests pinning `stateVersion` or the pending list: closed. `test_pass_driver_migration.py` (lines 113-124 pin 11 and 12) is named as an example, and the rule is stated. `test_task_clones_migration.py:645` compares against `max(numbers)` and is fine.
- Bucket and duplicate rules: closed. Rule stated per name, criterion 2 has a row for each bucket and for duplicates, and the Unverified assumptions cover the `--json` output when `gh` exits non-zero and the `bucket` field.
- List parse and pass-through in prose: closed. `scripts/required-checks.sh` is the single parser, with its syntax and config exit stated and criterion 5 testing each form. The prose callers pass fixed arguments only, and a malformed value fails closed in `ci-wait.sh` and `checks-evidence.sh` (criterion 6).
- Unbounded babysit wait: closed. `--bound 3600` is added to the manage.md call, 124 is handled, and criterion 8 tests it.
- Optional position ambiguity: closed. Options may follow the positionals, with or without the optional interval, and criterion 7 has rows for each.
- `run-pass.py` docstring: closed. Scope names the Config paragraph and the OPENED paragraph (around lines 89-90).

## Checks

- Grounding: `ci-wait.sh` is today a single `gh pr checks --watch --fail-fast` call. `checks-evidence.sh` has the logged-GREEN shortcut and the 124 and pass-through behavior the ticket describes. `run-pass.py` `ci_wait` is at line 1323. The `autoMerge` block in `templates/REPO.md` has the `requireChecks` comment the ticket says to fix.
- Docs: a grep of `agents/`, `commands/`, `docs/`, `scripts/allow.sh`, and `scripts/pass-context.sh` found no stale statement the Scope omits. The manage.md sites at lines 1194-1197, 1530-1532, 1605-1607, and 1714-1725 are covered, as are `docs/guide.md:150` and `commands/init.md`.
- Rule exception (item 17): the shortcut-skip is stated in `checks-evidence.sh` and manage.md step 3, both in Scope. No other statement of the shortcut exists.
- Overlap (item 14): ENG-180 shares only the migration number, which Scope handles.
- Risk high: the hotspots (a required name satisfied by one passing duplicate, `skipping` counted as passed, substring match, the GREEN shortcut honored, a malformed list read as empty, a dropped `--factory`) each have a failing-test criterion.

## Notes

- The config exit code is left to the header. The implementer should pick one distinct from the usage code (2), 124, and the codes `gh pr checks` returns (1, 8), so `run-pass.py` can tell it apart. A test can assert the distinction.

## Verdict
verdict: READY
