# ENG-142: Allow the nested code-repo.sh call and check every plugin-script call on a line

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated (the new rule is read-only and is not a merge or push rule); Plugin paths stay portable
- **Unverified assumptions**: Claude Code's permission checker evaluates a command substitution (`$(bash ... code-repo.sh ...)`) inside another command as its own subcommand against the allow rules
- **LOC estimate**: 35 (`collect_calls` and `CALL` in the test, one rule line and the usage header in `scripts/allow.sh`, the base-rule lists in `commands/upgrade.md` and `commands/init.md`, CHANGELOG)
- **Depends on**: none
- **On merge**: none
- **Source**: implementer and review findings on ENG-130, `tests/acceptance/test_allow_coverage.py` `CALL`; review `reports/ENG-142-review-4.md`

## Context

The three `ticket-lint.py ... --spec "$(bash ${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh ...)"` calls (`agents/spec-gate.md`, `agents/ticket.md`, `commands/manage.md` low-risk spec check) run `code-repo.sh` as a nested subcommand, and `scripts/allow.sh` grants no rule for it, so that call stops for approval interactively and is denied in a headless drive pass. The coverage test missed it because `CALL` in `tests/acceptance/test_allow_coverage.py` captures the rest of the line after a script mention in `rest` and `finditer` resumes after that match, so a second plugin-script mention on a line is never collected; and no test runs `allow.sh` without flags (the rule tests use `ALL_FLAGS`), so nothing pins which group a base rule lands in.

Docs: `commands/init.md` Permissions, `commands/upgrade.md` 1. Check

## Scope

- `tests/acceptance/test_allow_coverage.py`: change `CALL`/`collect_calls` so every mention on a line yields its own `Call`, and each call's subcommand and bare-form (`noargs`) are read only from the text between its mention and the next mention (or the end of the line), not from text that belongs to a later call. The interpreter and prefix detection keep working for the second mention (for example `python3 ... "$(bash ...code-repo.sh ...)"`).
- `scripts/allow.sh`: add a base-group rule (the unconditional rule set, granted with no flag) for `code-repo.sh`, which only reads git config and prints a path, so the three lint lines pass once collected. Update the usage header where it lists the scripts the base group allows.
- A test that runs `allow.sh` with no flags and asserts the `code-repo.sh` rule is both printed and written to the scratch repo's `.claude/settings.local.json`, in the shape of `tests/acceptance/test_pass_context.py` `AllowRuleTest.test_base_group_allows_pass_context_and_drive_cost` (a new test, or that test extended; the implementer picks the file).
- Every other statement of the base rule set gets `code-repo.sh`, as commit 949ca8d did for `pass-context.sh` and `drive-cost.py` (search `agents/`, `commands/`, `pipelines/`, `references/`, `docs/` for a sibling such as `pass-context.sh`; the review found these, as examples):
  - `commands/upgrade.md` 1. Check, Permissions check: the "Always look up" list of rules, so an owner whose rules predate this change is told the rule is missing;
  - the same section's list of scripts that need no flag (`allow.sh` grants these without a flag);
  - the same section's "What each missing rule costs" sentences: without the rule, the nested `code-repo.sh` call in the `ticket-lint.py --spec` lint of spec-gate, the ticket agent, and manage.md's low-risk spec check is denied in a drive pass;
  - `commands/init.md` Permissions: the base group list.
  `docs/guide.md` lists no allow rules (its script column names the scripts each component runs, not the rule set); edit it only if the search finds a base-rule list there.
- Existing tests in `tests/acceptance/` that pin the rule set `allow.sh` prints (examples: `test_allow_coverage.py` `test_base_rules_cover_the_prompt_scripts_and_push_and_rebase_need_with_prs`, the `allow.sh` tests in `test_checkout.py`): a test of the changed behavior gets the new expected value; any other keeps its expectation.
- `CHANGELOG.md` `## Unreleased`: one entry for the rule and the stricter test.
- If collecting the second mention surfaces any other uncovered script in `commands/`, `agents/`, `pipelines/`, or `references/`, resolve each as the test's existing policy does (an allow rule, or an `EXEMPT` entry with a reason) and list it in the report.

**Out of scope:** changing the prompt lines that call `ticket-lint.py`, the `PREFIX_BREAKER` rules, `allow.sh` flags, other `allow.sh` rules, a state migration (no `REPO.md` field or state format changes).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Collecting a line with two plugin-script mentions returns both calls, each with its own interpreter, subcommand, and bare-form flag; a test fails if the second mention is dropped, and one fails if the first call's subcommand or bare-form is read from the second call's text.
- [ ] A test feeds the collector the `ticket-lint.py ... "$(bash ${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh ...)"` shape and `problems` reports a call for the nested script when no rule covers it, and none when `allow.sh`'s printed rules cover it.
- [ ] (respec 1) A test runs `allow.sh` with no flags and asserts it prints and writes to the repo's `settings.local.json` a rule that allows `bash <scripts>/code-repo.sh` with arguments; the test fails at the base, and fails if the rule is moved into a flagged group such as `--with-prs`.
- [ ] `test_every_prompt_call_is_allowed_or_exempt` passes against the current prompts with the stricter collector.
- [ ] (respec 1) Every statement of the base allow rule set in `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` names `code-repo.sh`: `commands/upgrade.md`'s Permissions check looks it up, counts it among the rules that need no flag, and says what is denied without it, and `commands/init.md` Permissions lists it in the base group.
- [ ] Pre-existing tests keep their assertions except those that pin the printed rule set, which gain the new rule.
- [ ] No INVARIANTS.md regressions
- [ ] `commands.lint` and `commands.acceptance` pass.

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: the ticket was typed Chore although the new base rule changes what `allow.sh` grants the owner (and so acceptance would not run), no criterion pinned the rule to the no-flag group, and Scope named only the allow.sh header and `docs/guide.md` as readers of the base rule set, missing `commands/upgrade.md` Permissions check and `commands/init.md` Permissions.
- Changed: retyped to Bug with Context cause and `Docs:` line; added the no-flag `allow.sh` test criterion (modelled on `test_pass_context.py` `AllowRuleTest`) and the upgrade.md/init.md rule-list edits, following commit 949ca8d.
- Still stands: the branch's `CALL`/`collect_calls` change and its two collector tests, the `code-repo.sh` rule in the unconditional rule set, the allow.sh header line, and the CHANGELOG entry; the branch adds the no-flag test and the upgrade.md/init.md edits.
