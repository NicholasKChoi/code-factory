# Tech-lead report: batch ENG-141-ENG-141

Decision: opened stacked draft. No blockers, no untested hotspots.

- PR #199 https://github.com/NicholasKChoi/code-factory/pull/199, base main, new, head 041ca3824b8cd24ab29b41810a5dfb34b61c2b46, branch eng-141-merge-denial-handoff.

## Merge risk
**medium** - rewrites manager and agent prompt rules that every pass follows (denied-call handoff, call shape for merge.sh/push.sh/pr.sh); backward-compatible and a revert undoes it, but prompt prose has no test that pins it.

## Review focus
- commands/manage.md:38-52 - denied-call rule: wrong flag mapping or a stale-path rule counted as present sends the owner a useless or missing command; check flag list against scripts/allow.sh. No test (prompt prose).
- commands/upgrade.md:31-39 - permissions check must state the same current-rule definition as the denied-call rule. No test (prompt prose).

## Reviewed
Commit range origin/main...041ca38 (2 commits), 12 files, +125/-57, prose only. Checked invariants: Merging stays gated (no gh pr create/ready/merge added), Plugin paths stay portable (no absolute paths), Rules agree (no leftover $L/$G/$D shorthands in commands, agents, pipelines, references).

## Notes
- Review focus entries are prompt prose, which CLAUDE.md forbids wording tests for; not treated as untested hotspots.
- Stack footer lists only #199 (other open PRs are independent tasks).
