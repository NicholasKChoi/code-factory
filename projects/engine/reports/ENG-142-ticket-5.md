# ENG-142 ticket 5 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-142-allow-coverage-checks-every-call-on-a-line.md

## Summary

ENG-142, "Allow the nested code-repo.sh call and check every plugin-script call on a line", component
scripts, Milestone none, Risk standard, about 35 business-logic lines, no dependencies. I retyped it from
Chore to Bug, with Priority high. The reason: without the rule, the nested `code-repo.sh` call in the
`ticket-lint.py --spec` lint is denied in a headless drive pass. That lint runs in spec-gate, in the
ticket agent, and in manage.md's low-risk spec check. A workaround exists: the owner can add the rule by
hand.

Context now gives two causes:
- `allow.sh` has no `code-repo.sh` rule.
- The tests missed it. `CALL` and `finditer` drop the second mention on a line, and every `allow.sh`
  rule test uses `ALL_FLAGS`, so no test runs it without flags.

Context ends with `Docs: commands/init.md Permissions, commands/upgrade.md 1. Check`.

Criteria cover:
- the two-mention collector, which is unchanged;
- the nested ticket-lint/code-repo `problems` case, which is unchanged;
- (respec 1) a new no-flag `allow.sh` test, modelled on `test_pass_context.py`
  `AllowRuleTest.test_base_group_allows_pass_context_and_drive_cost`. It must assert the rule is both
  printed and written to `settings.local.json`. It must fail at the base, and fail if the rule moves to
  a flagged group;
- `test_every_prompt_call_is_allowed_or_exempt` with the stricter collector;
- (respec 1) every statement of the base rule set names `code-repo.sh`;
- pre-existing tests keep their assertions;
- INVARIANTS.md;
- lint and acceptance.

## Scope additions (from review 4)

- `commands/upgrade.md` 1. Check, Permissions check, in three places. Commit 949ca8d is the precedent;
  it made the same edits for `pass-context.sh` and `drive-cost.py`.
  - the "Always look up" list;
  - the list of scripts that need no flag;
  - the "What each missing rule costs" sentence: without the rule, the nested call in the spec lint is
    denied in a drive pass.
- `commands/init.md` Permissions: the base group list.
- `docs/guide.md`: I checked it at origin/main. It lists no allow rules, so it changes only if the
  implementer's search finds a rule list there.

## Branch work that stands

At tip b6b790f, these are already done:
- the `CALL`/`collect_calls` change and its two tests;
- the `code-repo.sh` rule in the unconditional rule set;
- the allow.sh header;
- the CHANGELOG entry.

Still to add: the no-flag test and the upgrade.md and init.md edits.

## Other

- Diagrams: none. The Diagrams section keeps the "no diagram required" line.
- Open questions: none.
- Overlap with other tickets: none found.
- Lint: `ticket-lint.py --graph ... --spec ... origin/main` exits 0 with no output.
- Spec-gate check: skipped. The ticket is `standard`, so spec-gate runs it.
- No migration is needed: no `REPO.md` field or state format changes, and 949ca8d had no migration
  either.
- For the manager: the TASK-GRAPH row title still reads "Allow coverage checks every call on a line".
  The ticket title changed, so update the row if titles are kept in sync. I did not edit TASK-GRAPH.md.
- No `## Proposed docs item`: the Docs line names existing docs.
