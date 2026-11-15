# ENG-028 implementer report 1

- Branch: eng-028-init-warn-automerge-no-ci, tip 60cc47a2386e98f3167a3b8205141a99aabe6d93, base origin/main.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-028-init-warn-automerge-no-ci

## Files
- commands/init.md: new "CI detection" bullet (`.github/workflows/` has a workflow file; Actions only), stated once. `babysit` default now refers to it (outcome unchanged). `autoMerge` bullet adds the warning ("no GitHub Actions workflows found", PRs never auto-merge while `requireChecks` is true), offers false or keep, states `requireChecks` stays true until the owner answers in the Confirm reply, and no warning with CI or empty `maxMergeRisk`. Confirm step now prints the warning and choice.
- CHANGELOG.md: Unreleased entry.

## Docs grep
docs/guide.md, README.md, templates/REPO.md: nothing says init sets or defaults `requireChecks` without regard to CI (template line 77 is just the field). No edits.

## Tests, codegen, build, lint
None apply: prose-only change. No unit tests, mutation checks, or Bug regression test (prose has no runnable test). No migration (no REPO.md field change). Lint/unit not run.

## Doc claims
Quoted in the diff of commands/init.md; each is a prompt instruction, not a behavior claim about code.

## Invariants
Rules agree: manage.md Auto-merge unchanged and consistent (ci-wait exit 0 required).

## Unverified assumptions added
None. Out-of-scope findings: none.

Status: needs_review
