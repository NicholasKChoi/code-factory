# ENG-045 simplify pass 1

Verdict: trimmed. New tip 63a5156d8defccc1f33b04380829d29c33c12304 (was 9dcffd8) on branch eng-045-agent-task-sync-own-commit-check. Nothing pushed.

Reviewed: markdown-only diff (agents/implementer.md, agents/docs.md, references/common.md, commands/manage.md, CHANGELOG.md). Loaded common.md, REPO.md styleSources, LESSONS.md (its one entry is scoped to scripts/** and migrations/**, so it does not apply).

Trims (comment bar: state each fact once):
- agents/implementer.md and agents/docs.md: dropped the parenthetical that restated the skip conditions, which common.md Checkouts already defines.
- references/common.md: dropped the sentence "A list command can fail the check only when origin/<branch> existed before the call", which restated the skip rule above it.

Tests: no code changed, so no unit tests were run. Diff is docs only.
