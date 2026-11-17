# ENG-078 ticket 2 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-078-auto-pull-main.md
Read at origin/main 5b13349. ticket-lint: clean.

## Summary

ENG-078 "Pull the main checkout automatically after a plugin merge" (Chore, scripts, standalone, Risk standard, about 110 LOC, no dependencies). It adds `scripts/pull-main.sh <path in code repo> <baseBranch>` with guards for branch, tracked changes, in-progress operations, and fast-forward only. It prints one line starting with `pulled`, `current`, or `skipped`, and a skip names its reason. It adds the base allow rule plus the doc lists that name base rules, and new manage.md step 0.2 text. The criteria cover the pulled and current results; nine skip rows (including rebase, cherry-pick, bisect); untracked files; no merge commit; the state dir resolving to the main checkout; the manage.md rule; allow coverage plus plain `allow.sh` printing the rule; the doc lists with no stale count; and shellcheck and acceptance passing.

## Findings folded in (spec-gate-1)

1. Scope now names the allow.sh header "Always allowed:" list, the init.md "base, always:" bullet, and the upgrade.md lookup list, "the other five still run" (reworded with no count), the no-flag sentence, and the missing-rule cost sentence.
2. New criterion: test_allow_coverage.py passes with manage.md calling pull-main.sh (no timeout/env/VAR= prefix), and plain allow.sh prints the rule.
3. Output shape: the first word is a stable status word (`pulled`/`current`/`skipped`), and a skip names a reason category listed in the usage header. Tests assert the word and the category, not the full text. Manage passes `"$FACTORY_DIR" <baseBranch>`. A criterion checks that the state dir resolves to the main checkout through code-repo.sh.
4. Context and Scope say the manage.md text is new, since no pull-handoff prose exists in commands/agents/pipelines/references. The script runs whenever a merged PR changed a plugin dir, in place of the Conventions "HEAD is not the new base tip" test. `current` and `pulled` file no handoff unless `bot/` changed. Drive's reconcile runs run step 0 as written, so it needs no separate edit.
Notes: rebase, cherry-pick, and bisect rows were added to the parametrized guard table.

## Diagrams

None (single component).

## Open questions

none

## Overlap

None found. There is no branch work for ENG-078 (the row is needs_spec, with no branch).
