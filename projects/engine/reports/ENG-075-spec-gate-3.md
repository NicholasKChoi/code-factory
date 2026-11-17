# ENG-075 spec-gate 3

Verdict: READY

Read at origin/main 61fc3263.

Both gate-2 gaps are closed:
- init.md is out of scope and the upgrade prose may point at it (init.md already documents `push.sh` under `--with-prs`).
- The flag rule is explicit. A base-group rule adds no flag, so a `checks-evidence.sh`-only gap prints plain `allow.sh`. `push.sh` adds `--with-prs`. A `gh pr merge` gap adds `--with-prs --with-merge`. The criteria cover each case.

Checked:
- `commands/upgrade.md` lines 28-37 match the ticket's description of the base prose: the `maxMergeRisk` condition, the lookup, and the command with `--with-prs --with-merge [--user]`.
- `scripts/allow.sh`: `next.sh`, `fold-knowledge.sh`, `discovery.sh`, `question-bot.sh start *`, and `checks-evidence.sh` are in the base group (lines 43-54). `gh pr create` and `push.sh` are under `--with-prs` (line 63). `gh pr ready` and `gh pr merge` are under `--with-merge` (line 64).
- No test asserts the upgrade.md prose. The only `checks-evidence.sh` tests exercise `allow.sh`'s rule, which is unchanged.
- `CHANGELOG.md` has `## Unreleased`. The Chore is prose only, with no code, no search criteria over code, Risk low, no invariants, On merge `none`, and no open questions.

## Notes

- A merge-only gap prints `--with-prs --with-merge`, although `allow.sh` strictly needs only `--with-merge` for that rule. The ticket states this explicitly ("as the existing command carries today"), so it is not a gap.
- The prose-only scenario criteria say to quote the base SHA. That is origin/main at implementation time.
