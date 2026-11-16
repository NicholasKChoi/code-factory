# ENG-051 spec gate 6

Verdict: NEEDS_SPEC

Read at origin/main after `git fetch origin`: scripts/allow.sh, commands/manage.md (Load state, Manager lock), commands/init.md (Permissions), tests/acceptance/test_checks_evidence.py and test_checkout.py (allow tests). Type Chore with Milestone none is not flagged, as instructed. Re-spec 6 changes only Scope 9, its criterion, and Out of scope; I checked those hardest. Everything re-spec 5 passed still stands (manage.md Load state text on main matches what the ticket quotes after ENG-054 and ENG-056).

## Gaps

1. **Scope 9 / Scope 1 / Out of scope - the denied `.sh` migration "names the allow command", but no allow command covers it.**
   - Scope 9 says no rule covers `.sh` migrations, and also that a denied `.sh` migration's message "names the allow command to run by hand". Scope 1 says a denial names "the `allow.sh` command that adds the rule (Scope 9)". For a migration there is no such rule, and Out of scope forbids adding one, so running plain `allow.sh` cannot cure the denial. An implementer would guess: name `allow.sh` anyway (misleading, the next pass is denied again) or invent a rule.
   - Proposed fix: split the two cases. A denied `upgrade-plan.sh` or `state-version.sh` names the plain `allow.sh` command (the repo has not re-run it). A denied `.sh` migration names the migration file and tells the owner to run `/code-factory:upgrade` (or the migration by hand) in a normal shell; it names no allow command. Reword Scope 9's sentence and the Scope 1 "a denial also names" clause accordingly.

2. **Acceptance criterion 20 (allow rules) vs Re-spec 6 "Changed" - whether a test asserts no `migrations/` rule.**
   - Re-spec 6 says it dropped the `migrations/` rule "and its test", but the criterion still reads "no rule for `.sh` files under `migrations/`; an acceptance case asserts none is added", and Scope 7 does not list such a case. The implementer cannot tell whether to write it.
   - Proposed fix: decide one way. Keep it and state the property: after plain `allow.sh`, no added rule names a path under the plugin's `migrations/` directory. Or delete the clause from the criterion. (Keeping it is cheap and guards the owner's Q61 decision.)

## Checks that pass

- **Grounded scope / Contracts**: `scripts/allow.sh` base `rules=(...)` array and the header's "Always allowed" list exist as described and lack `state-version.sh` and the new script. The rule form `Bash(bash $scripts/<name>.sh *)` matches the sibling rules. `commands/init.md` Permissions describes the base group as "the read-only and bookkeeping scripts and the state dir's files", which stays true with two read-only scripts, so the "check and fix if untrue" instruction is satisfiable. manage.md runs `state-version.sh "$FACTORY_DIR"`, which the `*` rule matches. The inner `state-version.sh` call from `upgrade-plan.sh` is not a separate permission check.
- **Testable criteria**: the allow criterion has a pattern to copy (`ChecksEvidenceAllowTest`: plain `allow.sh` output and settings contain the rule; the header's text before `--with-run` names the script). It fails at the base. The "no gh command" claim is testable with the existing `assertNotIn("gh pr", out)` pattern in test_checkout.py. No search criterion over code, no pinned counts.
- **Existing tests**: tests that run `allow.sh` (test_checkout.py ~1977-2017, test_checks_evidence.py, test_task_clones_migration.py 785-800) assert on specific rules, idempotence, and flags, not on a total rule count, so two added base rules do not break them. I grepped for count assertions and found none.
- **Open questions**: none. Q61 is reflected.
- **Invariants, dependencies, size, diagrams, On merge, Risk, Docs, Input validation, throwaway work**: unchanged from gate 5 and still hold. `allow.sh` is a plugin script and not a manager-prompt path beyond what the ticket already covers; Risk `high` is right.
- **Docs**: README and docs/guide.md mention allow rules only generically (no list of base scripts to go stale); init.md is covered by Scope 9.

## Notes

- Unverified assumption: Scope 1 and 9 rely on `claude -p` denying a call with no allow rule and the manager prompt noticing the denial. `commands/upgrade.md`'s Permissions check already states the denial, and no harness can fake it for manager prompts, so `none` is tolerable; consider listing "a headless pass sees a denied Bash call as a tool error it can act on" under Unverified assumptions.
- Scope 9 puts the new rules in the base group only. A repo that never re-ran `allow.sh` is already denied `state-version.sh` in Load state today; that existing behavior is out of scope.
