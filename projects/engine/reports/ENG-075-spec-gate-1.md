# ENG-075 spec-gate 1

Verdict: NEEDS_SPEC

## Gaps

1. Scope / Docs (check 13 and 11) - the ticket says `push.sh` is "the broad rule (passes any argument to `git push`) that `init.md` Permissions already recommends". It does not. `commands/init.md` Permissions (lines 166-173) describes `--with-prs` only as `gh pr create`, "Recommend it", and never mentions `push.sh`. `scripts/allow.sh` at origin/main (header lines 12-13, rule at line 63) puts `push.sh` under `--with-prs`. So the ticket quotes a claim the code does not support. The implementer would either write the false sentence or guess at what to say. It also leaves `init.md` untrue: an owner who accepts `--with-prs` on init's description gets a broad force-push-capable rule they were never told about, and the new upgrade prose would point at a doc that does not say it. Proposed fix: add `commands/init.md` Permissions `--with-prs` bullet to Scope, stating that it also allows `push.sh`, which passes any argument to `git push`. Reword the upgrade paragraph requirement as "states that `push.sh` is the broad rule (any argument to `git push`, so it can force-push or delete) and that the owner can decline it by omitting `--with-prs`", with no claim that init.md already recommends it. Drop the "nothing else describes this check" grep as the only docs sweep: also grep `allow.sh` and `--with-prs` in `commands/`, `docs/`, and `README.md`.

2. Acceptance criteria (check 2) - "when `push.sh` is missing the printed command carries `--with-prs`" holds, but nothing says what the printed command is when the owner declines `push.sh`. The existing command already hard-codes `--with-prs --with-merge`, so a base-only gap prints with no `--with-prs` while a merge-only gap prints with it. That is consistent. However, the ticket never says how the single command is built when `push.sh` is present but the merge rule is missing: the existing text always includes `--with-prs`, and the new scope says `--with-prs` only "when push.sh is missing". Propose stating the rule: flags are the union of what the missing rules need (`--with-prs` for `push.sh`, and also for the existing merge case as today; `--with-merge` for the merge rules; none for base-group scripts), and add a criterion that a merge-only gap still prints `--with-prs --with-merge`.

## Checked and fine

- `commands/upgrade.md` lines 23-32 hold the Permissions check as described. The lookup and the maxMergeRisk condition match.
- `allow.sh` base group has `next.sh`, `fold-knowledge.sh`, `discovery.sh`, and `question-bot.sh start *` (lines 51-54).
- Prose-only, Chore, risk low, no invariants, no unverified assumptions, On merge `none`, and no open questions are all acceptable.
- No overlap with other tickets was checked beyond the ticket text. `manage.md` line 1099 (denial handling) is correctly out of scope; note it also names the merge rules only.

## Notes

- `CHANGELOG.md` has `## Unreleased` as expected.
