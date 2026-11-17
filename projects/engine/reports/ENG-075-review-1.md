# ENG-075 review 1

Verdict: APPROVE (tip 57b9eb9, base main 61fc326)

## Blocking findings
None.

## Acceptance criteria
- Pre-existing tests untouched (diff is commands/upgrade.md and CHANGELOG.md only): pass.
- Rule detection (five rules named, one command, includes --with-prs when push.sh missing): pass; "Name every rule listed in neither file ... print one command".
- Scope of match (question-bot.sh stop does not count): pass; stated explicitly.
- No maxMergeRisk: pass; "those two lookups are skipped, the other five still run".
- Base-only gap has no --with-prs, push.sh gap does: pass.
- checks-evidence.sh-only gap prints plain allow.sh: pass; stated verbatim.
- Merge-only gap prints --with-prs --with-merge: pass.
- Flag union, each once: pass ("each at most once").
- CHANGELOG Unreleased entry: pass.
- Invariants: none apply (prose only); hold.

## Doc claims checked
- allow.sh grants next/fold-knowledge/discovery/question-bot start/checks-evidence without a flag: true (base `rules` array, scripts/allow.sh); push.sh under --with-prs, gh pr merge under --with-merge: true.
- push.sh passes any argument to git push, can force-push: true (init.md:171-172).
- init.md recommends --with-prs: true (init.md:172).
- Chore check: no owner-visible behavior change beyond the intended prose; no test assertions changed.

## Linter / bot
No scripts changed; commands.lint not run (no matching files). REPO.md has no reviewBot block, so section 3 skipped.

## Checklist
Every-diff items: no REPO.md field or state format change, so no migration; no plugin path references added (the existing `${CLAUDE_PLUGIN_ROOT}` form is kept); CHANGELOG entry present. A grep of commands/, agents/, references/, docs/, README.md found no other statement of the permissions check that contradicts it.

## Non-blocking notes
- commands/upgrade.md:44 "The `checks-evidence.sh` half fires whatever `requireChecks` is" keeps the word "half" from the old two-rule wording; "lookup" would read better now. Not wrong.

## Coverage
Reviewed the full diff, scripts/allow.sh rule groups, and init.md Permissions. Not applicable: UI inspection (no UI), reviewBot.
Cleanup: the first `checkout.sh remove` call used wrong arguments and failed; it was re-run with the project dir and finished (output tail not conclusive; the scratch at worktrees/review-eng-075-upgrade-allow-rules may remain as deferred cleanup).
