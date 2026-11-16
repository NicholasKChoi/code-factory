# ENG-057 implementer report 1

Status: needs_review
Branch: eng-057-upgrade-permissions-check-checks-evidence, tip 756b803f48a73ae69e58be5e834ce232dc2cc1f8
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-057-upgrade-permissions-check-checks-evidence
Base: main f774eafb4949727b376ff1990f361b0b3dd87bbb

## Files
- commands/upgrade.md: Permissions check looks up the `gh pr merge` and `checks-evidence.sh` rules independently across both settings files; prints the same `--with-prs --with-merge` command when either is missing; fires regardless of `requireChecks`.
- commands/manage.md: Auto-merge denial paragraph covers a denied `checks-evidence.sh`; remedy stays `--with-merge`.
- CHANGELOG.md: Unreleased entry.

## Prose-only Bug record
Scenario: maxMergeRisk set, settings.local.json has a `gh pr merge` rule and no `checks-evidence.sh` rule, user settings has neither.
Base prose (commands/upgrade.md @ f774eaf): "when `REPO.md` `autoMerge.maxMergeRisk` is set and neither ... lists a `gh pr merge` rule in `permissions.allow`, print the command" - merge rule present, so silent.
Changed prose: "look up each rule independently across [both files]: a `gh pr merge` rule, and a rule for `checks-evidence.sh` ... When either is listed in neither file, print the command that adds them" - prints. Both rules present (even split across files) is silent; empty maxMergeRisk never reaches the lookup.
manage.md base: "When the permission check denies `gh pr ready` or `gh pr merge`, stop merging..." now "`gh pr ready`, `gh pr merge`, or `checks-evidence.sh`".

## Doc claims
- "`allow.sh` is idempotent and re-running it is harmless": scripts/allow.sh (ticket Context states idempotent; not re-run by me).
- "`--with-merge` adds the `checks-evidence.sh` rule too": scripts/allow.sh line 40 in the always-allowed list.

## Tests / checks
No code changed; no unit tests, mutation checks, codegen, build, or lint applicable (lint covers scripts only, untouched). No tests edited.
Invariants: `${CLAUDE_PLUGIN_ROOT}` kept in both printed commands; no merge path added; both files name checks-evidence.sh, gh pr ready, gh pr merge. init.md untouched (still true).

Unverified assumptions added: none. Out-of-scope findings: none.
