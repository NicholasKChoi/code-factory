# ENG-075: Upgrade permissions check names missing allow rules for next, fold-knowledge, discovery, question-bot start, and push

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 12 (one prose paragraph in commands/upgrade.md plus a changelog entry)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "upgrade permissions check does not detect the new allow.sh rules" (from the ENG-073 spec-gate)

## Context

Prose only: the fix changes the instructions in `commands/upgrade.md` that the upgrade command's agent follows; no script, migration, or code a test can run changes. `scripts/allow.sh` grants rules for `next.sh`, `fold-knowledge.sh`, `discovery.sh`, `question-bot.sh start`, and `checks-evidence.sh` in its base group (the `rules` array every run adds, no flag needed), and `push.sh` plus `gh pr create` under `--with-prs`; `gh pr merge` is under `--with-merge`. An owner who ran `allow.sh` before the newer rules existed keeps the old settings, and `commands/upgrade.md` Permissions check (section 1) only looks for the `gh pr merge` and `checks-evidence.sh` rules, so a headless drive pass is denied on those calls with no hint why.

`commands/init.md` Permissions already documents `push.sh` under the `--with-prs` bullet (that it passes any argument to `git push`, force-push included) and recommends the flag, so the upgrade prose can point there for scope and flags; init.md needs no change. (respec 2)

## Scope

- `commands/upgrade.md`, section 1 Check, the Permissions check paragraph: extend the same check, using the same lookup (each rule independently across `<code repo>/.claude/settings.local.json` and `~/.claude/settings.json`, any `permissions.allow` entry containing the script name, path not matched). The additional rules to look up: `next.sh`, `fold-knowledge.sh`, `discovery.sh`, `question-bot.sh start` (entry must contain `question-bot.sh start`, since only `start` is allowed), and `push.sh`.
- The new lookups do not depend on `autoMerge.maxMergeRisk` (those scripts are used by every drive pass); the existing `gh pr merge` and `checks-evidence.sh` lookups keep their condition.
- The check names each missing rule (by script) and prints one command, not one per rule. The command is `allow.sh` whose flags are the union of what the missing rules need, following the group each rule sits in in `scripts/allow.sh`: no flag for a base-group rule (the four new base-group scripts and `checks-evidence.sh`), `--with-prs` when `push.sh` is missing, and `--with-prs --with-merge` when the `gh pr merge` rule is missing (as the existing command carries today). It keeps `[--user]` and the repo-dir argument as the existing command shows. So a gap of only `checks-evidence.sh` prints plain `allow.sh` with no flag, which the base prose does not (it prints `--with-prs --with-merge` whenever either merge-condition rule is missing). (respec 2)
- The paragraph states what each missing rule costs, in the style of the existing "Without the merge rule ..." sentence, and states that `push.sh` is the broad rule (any argument to `git push`, so it can force-push or delete) and that the owner can decline it by omitting `--with-prs`. It may point at init.md Permissions for the scope of each flag and say init recommends `--with-prs`, which init.md does at the base. (respec 2)
- Docs the change makes untrue: the upgrade paragraph's own statement that the check looks for only the merge and `checks-evidence.sh` rules, and its statement that the printed command always carries `--with-prs --with-merge`. A sweep of `allow.sh` and `--with-prs` in `commands/`, `docs/`, and `README.md` found no other description the change makes untrue (`commands/init.md` and `commands/manage.md` already describe `--with-prs` as granting `push.sh`). (respec 2)
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** changing `scripts/allow.sh` or its rules; `commands/init.md` (already accurate); a script that performs the check (the check stays prose); migrations (no `REPO.md` field or state format changes); the `manage.md` denial handling.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Pre-existing tests keep their assertions; the change is prose only (Chore).
- [ ] Prose-only scenario, rule detection: given `settings.local.json` and `~/.claude/settings.json` that hold between them the merge and `checks-evidence.sh` rules but none for `next.sh`, `fold-knowledge.sh`, `discovery.sh`, `question-bot.sh start`, or `push.sh`, the corrected prose has the upgrade agent name all five and print one `allow.sh` command that includes `--with-prs`; the base prose names none of them. The implementer's report quotes the base prose (file and base SHA) and the changed prose.
- [ ] Prose-only scenario, scope of the match: a settings entry for `question-bot.sh stop` (or any non-`start` form) does not count as the `question-bot.sh start` rule; the prose says so.
- [ ] Prose-only scenario, no `maxMergeRisk`: with `autoMerge.maxMergeRisk` empty and the five rules absent, the prose still has the agent name them and print the command; the `gh pr merge` and `checks-evidence.sh` lookups stay skipped.
- [ ] When only base-group rules are missing, the printed command carries no `--with-prs`; when `push.sh` is missing it does. (respec 1)
- [ ] Prose-only scenario, `checks-evidence.sh`-only gap: with `maxMergeRisk` set, every other rule present, and only the `checks-evidence.sh` rule missing, the prose has the agent name it and print `allow.sh` with neither `--with-prs` nor `--with-merge`; the base prose prints `--with-prs --with-merge` for this case. (respec 2)
- [ ] Prose-only scenario, merge-only gap: with every other rule present and only the `gh pr merge` rule missing, the printed command still carries `--with-prs --with-merge`, as the base prose's command does. (respec 1)
- [ ] Prose-only scenario, flag union: with `push.sh` and the `gh pr merge` rule both missing, one command carries `--with-prs --with-merge` once each. (respec 1)
- [ ] A `CHANGELOG.md` `## Unreleased` entry states the check now names the five rules and the single command it prints.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: the ticket claimed init.md already recommends `push.sh` (it describes `--with-prs` only as `gh pr create`), and the printed command's flags were not defined for a merge-only gap.
- Changed: `init.md` `--with-prs` bullet added to Scope, the upgrade prose no longer claims init recommends `push.sh`, the docs grep widened, flags defined as a union, criteria added for merge-only gap, union, and init.
- Standing: nothing was implemented yet; the lookup, `maxMergeRisk`, and Chore scope are unchanged.

## Re-spec 2 - 2026-11-16

- Underspecified: Re-spec 1 read a stale init.md (origin/main 61fc326 already documents `push.sh` under `--with-prs`), and the flag rule left a `checks-evidence.sh`-only gap ambiguous.
- Changed: dropped the init.md Scope item and criterion (init is now out of scope and the upgrade prose may point at it); flags follow `scripts/allow.sh` groups, so `checks-evidence.sh` (base group) adds no flag, with a new criterion for that gap.
- Standing: nothing was implemented yet; the lookup, the five new rules, `maxMergeRisk` condition, union rule, and Chore scope are unchanged.
