# ENG-091 spec gate 4

Verdict: NEEDS_SPEC

Read at origin/main: commands/manage.md (Auto-merge, Stale PR body), agents/tech-lead.md (steps 3-6, PR body), scripts/next.sh, templates/ticket.md, REPO.md.

## Gaps

1. Contracts / Testable criteria (items 2, 13) - Scope and criterion 2 define only the badge prefix. They never say what follows it. Today tech-lead.md step 4 is `gh pr create --draft --base ... --head ...` with no title or title source anywhere in the file (grep for "title" finds nothing). So the existing title text is undefined, and the ticket's own premise ("the PR title" that step 5 rewrites and manage.md passes as `--subject`) has no defined content. An implementer must guess: ticket title, or a Summary line, or something else. A multi-ticket PR has no rule at all, and neither does hygiene (the title is said to carry no ticket id, but the ticket title is stored with no id, so this works only if that is the source). Proposed fix: state the title as `<badge> <text>`, where text is the ticket's title (the `# <id>: <title>` heading with the id and colon removed) for a single-ticket PR, and say what it is for a multi-ticket PR (for example the first ticket's title in graph order, or the highest-type ticket's). Say that step 4 passes it with `--title`.

2. Testable criteria (item 2) - the order `feat > fix > chore > docs` for a mixed-type PR has no source in the design, CONTEXT.md, PROJECT.md Decisions, or an owner answer. Proposed fix: cite the owner answer, or mark this `owner` and have the owner confirm the order. The order is plausible, but the implementer must follow it even if it is wrong.

## Checked and fine

- Grounded scope: manage.md Auto-merge, the Stale PR body pattern, `next.sh report` (id `pr-<n>` is accepted and agent names like `merge-body` fit its form), and tech-lead steps 4-5 all exist as described. Ticket Types (Feature | Bug | Chore | Docs) match the badge map.
- Risk `standard` is right: no criticalPaths entry is touched (scripts/lock.sh, migrate-state.sh, bot/sync.py, checkout.sh symbols). Prose only; no migration needed.
- Invariants and On merge `none` are consistent; open questions are none.
- Unverified assumptions list the `gh pr merge --subject/--body-file` and PATCH `title` behaviors.
- Other statements of merge command or commit content: only manage.md Auto-merge, common.md hygiene, and manage.md line 386 (state commits); the Scope grep covers them.
- Body-file name `pr-<n>-<agent>-<k>.md` does not match the stale-body pattern; the glob at manage.md ~1020 is `pr-*-stale-body-*.md`, so no collision.

## Notes

- Criterion 1 is met by an implementer-report record of base and changed prose. That is the best a prose-only ticket allows; fine.
- The "first one or two non-empty lines" Summary rule is arbitrary but is a rule, not a pinned value; acceptable.
