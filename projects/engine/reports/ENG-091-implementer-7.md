# ENG-091 implementer 7

Branch eng-091-squash-commit-type-badge-and-body, tip 3c189a9e1bf155f1e871e4727c256042c301fe62 (base aa5e663f3da15734ac36c22cbf09572279a7b463), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-091-squash-commit-type-badge-and-body.

## Files
- agents/tech-lead.md: step 4 passes `--title "<PR title>"`; step 5 update PATCH adds `-F title=`; new "PR title" rule (badge by Type, highest wins feat > fix > chore > docs, text from highest-type ticket, first in graph order on a tie, no ids).
- commands/manage.md: Auto-merge merge line adds `--subject`/`--body-file` for squash/merge, none for rebase; new "Commit message" paragraph (subject, body-file lines and derivations, path via `next.sh report pr-<n> merge-body`, removal after the call); Commits section points to it.
- CHANGELOG.md: one Unreleased entry.

## Prose-only Bug record (criterion 1)
Prose-only chore, no runnable code. Base prose (commands/manage.md Auto-merge at aa5e663): "`gh pr merge <n> --<method> --match-head-commit <pin>`, adding `--admin` when `admin` is true" - no subject or body, so GitHub's default subject (title + ` (#<n>)`) and no context body. Changed prose: "With `method` `squash` or `merge`, the call also passes `--subject "<PR title>"` and `--body-file <file>`" and Commit message: subject "exactly as read, with no ` (#<n>)`"; body: summary lines skipping the issue line (`Fixes #86` dropped), `Source:` kind (`GitHub issue #86` gives `GitHub issue`), `Pipeline:` standalone for Milestone none and non-Docs.

## Grep and consistency
Grepped commands, agents, pipelines, references, README, templates, docs for PR title / merge command / commit-message statements; only manage.md Commits needed a pointer. references/common.md untouched.

## Tests and checks
- Lint (commands.lint): passed, no output. Unit (`bot/tests`): 83 tests OK, 21 skipped (no discord.py). Codegen/build: not set.
- No unit or acceptance spec added (prose only, no criterion names a spec). I started the full acceptance suite by mistake; it exceeded the 120s tool limit and went to background (task bf9zp8m3t, I could not stop it; no result seen). It is acceptance-test's to run, so no result is claimed.
- Mutation checks: none (no tests).
- Doc claims: "A failed PATCH is handled as step 3 says for a stale body" (tech-lead.md step 5; step 3 holds the stale-body save rule). "run no merge call ... `merge-failed` class and the detail `no merge body file`" is my own choice for the case where next.sh fails; the ticket was silent, and the `merge-failed` definition says "a merge that ran", so review may want a different class.
- Unverified assumptions: no new ones beyond the ticket's list.
- Invariants: Rules agree across agents (title rule stated in tech-lead.md, applied in manage.md; common.md unchanged); Merging stays gated (only arguments added to the existing merge call).

## Out-of-scope findings
None.

Status: needs_review
