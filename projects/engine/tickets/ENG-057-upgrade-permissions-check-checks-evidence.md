# ENG-057: Upgrade permissions check also detects a missing checks-evidence allow rule

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents (commands/upgrade.md, commands/manage.md, commands/init.md state the same permission rules); Plugin paths stay portable (keep `${CLAUDE_PLUGIN_ROOT}` in every printed command); Merging stays gated (the change only widens denial-handling prose in commands/manage.md Auto-merge and adds no merge path)
- **Unverified assumptions**: none
- **LOC estimate**: 15 (prose in commands/upgrade.md, and commands/manage.md if the denial paragraph is touched; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md "scripts/allow.sh and commands/upgrade.md Permissions check" item, found by the ENG-049 implementer

## Context

This is a prose-only fix: no script, migration, or code a test can run changes. `scripts/allow.sh` already
puts the `checks-evidence.sh` rule in its always-allowed list (the `rules` array), and it is idempotent, so
re-running it adds the missing rule. The defect is the detector: `commands/upgrade.md` "Permissions
check" decides the owner needs `allow.sh` only when no settings file lists a `gh pr merge` rule. A repo
that ran `allow.sh --with-merge` before the checks-evidence rule existed has the merge rule and lacks the
`checks-evidence.sh` rule, so the check stays silent and every headless auto-merge call to
`checks-evidence.sh` is denied (it fails safe, but PRs wait on the owner). Existing tests did not catch it
because the check is prose and `tests/acceptance/test_checks_evidence.py` only covers what `allow.sh`
adds. Same-pattern places: `commands/manage.md` Auto-merge denial paragraph names only `gh pr ready` and
`gh pr merge` denials; `commands/init.md` Permissions read-back checks only the owner's chosen groups
(it is correct, the base group is always chosen, so it needs no change).

## Scope

- `commands/upgrade.md` Permissions check: with `autoMerge.maxMergeRisk` set, the check also fires when
  neither settings file (`<code repo>/.claude/settings.local.json`, `~/.claude/settings.json`) lists a
  rule for `checks-evidence.sh`, where "lists a rule" means any `permissions.allow` entry containing
  `checks-evidence.sh` (path matching is out of scope). This half fires regardless of `requireChecks`:
  it is harmless because `allow.sh` is idempotent, and the prose says so rather than gating on it. It prints the same
  `allow.sh --with-prs --with-merge` command, and its closing sentence states what a missing
  checks-evidence rule does (the auto-merge's checks-evidence call is denied) alongside the merge-rule
  case. Each rule is looked up independently across both files, so a repo with one rule and not the
  other still triggers it.
- `commands/manage.md` Auto-merge: the paragraph that handles a denied `gh pr ready` or `gh pr merge`
  also covers a denied `checks-evidence.sh` call, with the same Needs-you handling. manage.md keeps its
  existing `allow.sh --with-merge` remedy (the checks-evidence rule is in `allow.sh`'s always-allowed
  list, so `--with-merge` already adds it) and does not add `--with-prs`, which stays the separate
  `gh pr create` denial sentence; only the denial trigger and the "allows them" wording change.
- No change to `scripts/allow.sh` (already adds the rule); no migration (no REPO.md field, state file
  format, or state dir layout changes).
- `CHANGELOG.md` `## Unreleased` entry.
- Docs: `commands/init.md` Permissions needs no edit unless the new wording makes a statement there untrue.

**Out of scope:** matching the rule's plugin path against the current plugin install path (a plugin
update that moves the path); changing what `allow.sh` adds; the other Auto-merge BACKLOG items.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Prose-only scenario: `autoMerge.maxMergeRisk` set, the repo's `settings.local.json` lists a
  `gh pr merge` rule and no rule naming `checks-evidence.sh`, `~/.claude/settings.json` lists neither.
  The corrected Permissions check says to print the `allow.sh` command; the base prose says the
  permissions are fine (silent). The implementer's report quotes the base prose (file and base SHA) and the changed prose.
- [ ] Scenario: both rules present in either file (even split across the two files) produces no print;
  `maxMergeRisk` empty produces no print whatever the settings hold.
- [ ] A manager that sees `checks-evidence.sh` denied is told to stop merging and put the `allow.sh`
  command under Needs you, the same as for a denied `gh pr merge`.
- [ ] (respec 1) Every printed command in both files keeps `${CLAUDE_PLUGIN_ROOT}`; the command printed by
  `commands/upgrade.md` still passes `--with-prs --with-merge`, and `commands/manage.md` still prints
  `--with-merge`.
- [ ] (respec 1) `commands/upgrade.md` and `commands/manage.md` agree on which rules Auto-merge needs: both files
  name `checks-evidence.sh`, `gh pr ready` and `gh pr merge`.
- [ ] (respec 1) With `maxMergeRisk` set and `requireChecks` false, a repo lacking the `checks-evidence.sh` rule
  still gets the print (the check does not depend on `requireChecks`).
- [ ] `CHANGELOG.md` Unreleased describes the fix.
- [ ] No INVARIANTS.md regressions, including Merging stays gated (the manage.md edit adds no new merge path)

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: manage.md's remedy command vs upgrade.md's, the Merging stays gated invariant, whether the new check depends on `requireChecks`, and what "lists a rule" matches.
- Changed: manage.md keeps `--with-merge`; the `--with-prs --with-merge` criterion is limited to upgrade.md; the agreement criterion names the three needs; invariant added; check fires regardless of `requireChecks`; "lists a rule" defined.
- Stands: Context and root cause, the prose-only scenario, and the CHANGELOG scope are unchanged.
