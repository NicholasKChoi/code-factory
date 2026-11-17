# ENG-075 implementer report 1

- Branch eng-075-upgrade-allow-rules, tip 57b9eb9f5b1b9fa5664ca5c9261ae6bb8a4b1f7b, base 61fc3263d8cca1930d341e55da91d9aab5f0d11f (main).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-075-upgrade-allow-rules (new checkout, no own-commit check needed).

## Files
- commands/upgrade.md: Permissions check paragraph rewritten.
- CHANGELOG.md: one Unreleased entry.

## Prose-only Bug/Chore evidence (base 61fc326, commands/upgrade.md)
Base: "when `REPO.md` `autoMerge.maxMergeRisk` is set, look up ... a `gh pr merge` rule, and a rule for `checks-evidence.sh` ... When either is listed in neither file, print ... `allow.sh --with-prs --with-merge [--user] ...`". It names none of next/fold-knowledge/discovery/question-bot start/push, skips everything when maxMergeRisk is empty, and always prints both flags.

Changed: always looks up `next.sh`, `fold-knowledge.sh`, `discovery.sh`, `question-bot.sh start` ("an entry for `question-bot.sh stop` or any other form does not count"), `push.sh`; merge and `checks-evidence.sh` lookups only when maxMergeRisk is set ("with `maxMergeRisk` empty those two lookups are skipped, the other five still run"); names each missing rule, prints one command `allow.sh [--with-prs] [--with-merge] [--user] ...` with flags as a union: none for base-group rules including checks-evidence.sh ("a gap of only `checks-evidence.sh` prints plain `allow.sh`"), `--with-prs` for push.sh, `--with-prs --with-merge` for merge. States push.sh is broad (force-push/delete) and can be declined by omitting `--with-prs`; per-rule cost sentences added. Each criterion scenario (five-rule gap, stop entry, empty maxMergeRisk, base-only gap, checks-evidence-only gap, merge-only gap, union) is covered by those sentences.

## Doc claims
- "`allow.sh` grants these without a flag": scripts/allow.sh `rules` array (base group) vs lines 63-64 for flags.
- "`push.sh` ... passes any argument to `git push`": scripts/allow.sh header and init.md Permissions.
- "init.md Permissions ... recommends `--with-prs`": per ticket, init.md at base.
- Cost sentences for next/fold-knowledge/discovery/question-bot/push say the call is denied; push one says "push of a task branch" (drive pass push.sh use, manage.md:1289).

## Tests / checks
No tests (prose only, no test run applies). No mutation checks. Pre-existing tests untouched. Lint/build/unit not run (no code or scripts changed; the diff is two markdown files). Not reproduced: none else.

## Invariant check
No INVARIANTS regressions expected; only a prose paragraph and changelog changed. Status: needs_review. No out-of-scope findings; no unverified assumptions added.
