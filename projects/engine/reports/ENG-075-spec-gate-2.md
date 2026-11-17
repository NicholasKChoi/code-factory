# ENG-075 spec-gate 2

Verdict: NEEDS_SPEC

Read at origin/main 61fc3263.

## Gaps

1. Scope / Acceptance criteria (check 13, check 2) - the re-spec's premise about `commands/init.md` is false at the base. Scope says the `--with-prs` bullet "describes the flag only as `gh pr create`" and must be changed to say it also allows `push.sh`. At origin/main (commit f5133df, "allow.sh: allow the scripts prompts call; push.sh under --with-prs") `commands/init.md` Permissions, the `--with-prs` bullet already reads: "`gh pr create`, ... and `push.sh`, which pushes branches (it passes any argument to `git push`, force-push included). Recommend it." The init edit is therefore a no-op, and the criterion "the init bullet states the flag also allows `push.sh` and that it passes any argument to `git push`" already holds at the base, so no change can fail it. The ticket also says the sweep found no other doc to fix, which stays true. Gate 1 saw an older init.md; main moved. Proposed fix: drop the init.md Scope item and its criterion. Say init.md already documents `push.sh` under `--with-prs`, so the upgrade prose may point at init.md Permissions for the scope and flags (it may now truthfully say init recommends `--with-prs`). Remove "init" from the Docs-made-untrue list; the changelog and the upgrade paragraph's own "only looks for merge and checks-evidence" statement remain.

2. Scope / Acceptance criteria (check 2) - the flag rule does not say what is printed when only the existing `checks-evidence.sh` rule is missing. Today's prose prints `--with-prs --with-merge` for that case, but `checks-evidence.sh` is in allow.sh's base group, so the union rule ("no flag for base-group scripts; `--with-prs --with-merge` when a merge rule is missing") gives a plain command, while "as the existing command carries today" gives the flags. An implementer must guess. The `checks-evidence.sh` lookup still runs only when `maxMergeRisk` is set. Proposed fix: state it. Either `checks-evidence.sh` counts as a base-group rule, so it adds no flag, and a gap with only it prints plain `allow.sh`. Or it keeps `--with-merge` as today. Add a criterion for the chosen case. The first is the minimal and accurate one, since the base-group rule needs no flag.

## Checked and fine

- `commands/upgrade.md` section 1 Permissions check holds as described: the lookup, the `maxMergeRisk` condition, and the command with `--with-prs --with-merge [--user]`.
- `scripts/allow.sh`: `next.sh`, `fold-knowledge.sh`, `discovery.sh`, and `question-bot.sh start *` are in the base group, and `push.sh` plus `gh pr create` are under `--with-prs`.
- `commands/manage.md` line 1289 describes `--with-prs` as allowing both `gh pr create` and `push.sh`, which is correct, and is rightly out of scope.
- Prose-only Chore, risk low, no invariants, no open questions, On merge `none`, and Unverified assumptions `none` are acceptable. `CHANGELOG.md` has `## Unreleased`.
- The "five rules" in the changelog criterion is the ticket's own list, not a stale count.

## Notes

- The prose-only scenario criteria cite the "base prose (file and base SHA)"; the base SHA to quote is whatever origin/main is at implementation time.
