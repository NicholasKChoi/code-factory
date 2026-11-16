# ENG-057 spec gate 1

Verdict: NEEDS_SPEC (two small gaps, both fixable by the ticket agent; none need the owner)

Read at origin/main: commands/upgrade.md (Permissions check, lines 23-29), commands/manage.md (checks-evidence call ~785, Auto-merge denial paragraph 1070-1073), scripts/allow.sh, commands/init.md Permissions, tests/acceptance (no test reads the upgrade.md or manage.md prose), INVARIANTS.md, REPO.md criticalPaths.

## Gaps

1. Scope / Criteria (manage.md remedy command) - Scope says manage.md's denial paragraph gets "the same remedy command" as upgrade.md, and a criterion says every printed command "still passes `--with-prs --with-merge`" and that the two files "agree on which rules Auto-merge needs". But manage.md today prints `allow.sh --with-merge [--user] <code repo>` (no `--with-prs`; `--with-prs` is a separate `gh pr create` denial sentence), while upgrade.md prints `--with-prs --with-merge`. An implementer cannot tell whether to add `--with-prs` to the manage.md command (which would change the existing gh pr create split) or to leave it. Proposed fix: state that manage.md keeps `--with-merge` (the checks-evidence rule is in allow.sh's always-allowed list, so `--with-merge` already adds it) and extends only the denial trigger and the "allows them" wording; restrict the `--with-prs --with-merge` criterion to upgrade.md's printed command, and make the agreement criterion read "both files name the same three needs: checks-evidence.sh, gh pr ready, gh pr merge".
2. Invariants - the field omits "Merging stays gated" (Paths include commands/manage.md; the ticket edits manage.md Auto-merge). The change only widens the denial-handling prose and adds no new merge path, so there is no conflict, but the field should list it, and the final criterion "No INVARIANTS.md regressions" should be checked against it. Proposed fix: add that entry to Invariants.

## Notes (non-blocking)

- The new trigger fires whenever `maxMergeRisk` is set, but manage.md calls `checks-evidence.sh` only with `requireChecks` true (line ~784, "With `requireChecks` false the pass does not call the script"). A repo with `requireChecks` false would be told to add a rule it never uses. Harmless since allow.sh is idempotent, but either gate the new half on `requireChecks` true (and say so in Scope and the criteria) or state that it fires regardless.
- "lists a rule for the plugin's checks-evidence.sh script" is under-specified at the matching level; suggest "any `permissions.allow` entry containing `checks-evidence.sh`" (consistent with the existing loose "lists a `gh pr merge` rule"). Path matching is already declared out of scope.
- Ticket Context is accurate against the code: allow.sh has the checks-evidence rule in `rules`, upgrade.md's check names only `gh pr merge`, init.md Permissions needs no edit. CHANGELOG has `## Unreleased`. Risk low is right (no criticalPaths or strong-model trigger). On merge `none` is correctly formed. No migration needed.
- Check 14 (throwaway work): not examined against TASK-GRAPH.md in depth; no overlap noticed.
