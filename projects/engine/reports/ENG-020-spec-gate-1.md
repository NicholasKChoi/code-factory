# ENG-020 spec gate 1

**Verdict: READY**

Checked at origin/main:

- Grounded scope: `git grep` over `agents/`, `commands/`, `pipelines/`, `references/`, `scripts/` finds `gh pr edit` only at `agents/tech-lead.md:89` (step 5) and `agents/rebase.md:48,52` (Bookkeeping 1 and 2). `scripts/pr-comments.sh` only reads through `gh api --hostname`. `pipelines/retro.md` uses `gh issue create --body-file`, which is not a PR edit. The ticket's grep claim holds.
- No test in `tests/` or `bot/` depends on `gh pr edit`. The fake gh in `tests/acceptance/test_fixture.py` only covers `gh pr list`.
- Criterion 3 is a doc-wording search, which is allowed. It holds in the end state, because the change removes both occurrences and adds none.
- Invariants: "Rules agree across agents" and "Merging stays gated" are both named. PATCH sends only `body` and `base`, so it does not open, un-draft, or merge a PR.
- Risk is low: no `criticalPaths` entry or strong-model trigger applies to agent prompt text.
- Unverified assumptions are listed. On merge is `none`. There are no open questions and no dependencies.
- CHANGELOG `## Unreleased` exists.

## Notes (non-blocking)

- Send `base` with `-f base=<parent>` (raw string), not `-F`. `-F` type-converts values such as `true` or numeric branch names. Keep `-F body=@<file>` for the body.
- `rebase.md` does not read the current body today, so the `gh pr view <n> --json body` step in Scope is new text, not a change to existing text. Say so in the implementer's notes.
- The TASK-GRAPH row title ("Name the gh api PATCH fallback for PR edits") differs from the ticket title. The manager can align them.
