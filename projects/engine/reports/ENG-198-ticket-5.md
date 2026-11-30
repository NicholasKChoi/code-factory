# ENG-198 ticket 5 (re-spec 2)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-198-standalone-behind-conflict-resolve.md`

## Summary

ENG-198, "Resolve a conflicting base-behind standalone PR without the owner". It is a prose-only Bug in `commands` (manage.md Rebases and Rework in place, agents/rebase.md, agents/implementer.md, agents/docs.md, docs/guide.md, README.md), about 80 LOC, risk `standard`, and depends on ENG-184. I read it at the ENG-184 tip `b8f2007` (the task checkout and origin both hold it; the graph still records 7d5c8ed). This re-spec adds the gap from spec-gate-4.

- **Docs rows:** the base-behind caller also serves docs PRs, and Gate order's `ready, rework` row and `pipelines/docs.md` delivery run `code-factory:docs` in the implementer's place. When the rebase agent aborts on a Docs row, the row now takes the same `(rebase)` rework, which launches the docs agent. It does not go under Needs you.
- **agents/docs.md:** gets the merge step. It merges `origin/<baseBranch>` (never rebases or force-pushes) and resolves each conflict so the docs stay true of the merged code. When the resolution needs a code change or a doc claim the ticket does not name, it reports `needs_spec`.
- **New criterion:** "Scenario B for a Docs row".
- **Wider criteria:** the rule, escalation, and docs criteria now also cover `agents/docs.md` and README.

I folded in two more items:
- Spec-gate-4's Note: Scope now names the Rebase-kind opening sentence and "never to an implementer" as statements to update.
- A missed doc site from the pattern search: the README elided-agents sentence says the agent "steps in on a stack conflict". It is now in Scope, the docs criterion, and the `Docs:` line.

Criteria cover scenarios A to D, the Docs-row scenario, the agreement of the rule's statements, the docs, unchanged `test_rebase.py`, and invariants.

## Diagrams

The flowchart is kept. The rework node now reads "implementer, or docs agent for a Docs row".

## Open questions

none

## Searches (items 2, 11, 17)

- **Tests:** only `tests/acceptance/test_rebase.py` touches rebase behavior, and it is unchanged. No test asserts prompt wording.
- **Docs:** I searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` for "never rebase", "force-push", "stack conflict", "stays with the owner", and "never to an implementer". The hits needing edits are manage.md (Rework in place Rebase kind; Rebases exit list and last paragraph), `docs/guide.md` (the `PR` row and the `rebase` agent row), README.md line 49, and `agents/rebase.md` description. These need no edit:
  - `commands/init.md` and `commands/upgrade.md`: permission text about `rebase.sh`.
  - `agents/tech-lead.md`: "only the rebase step force-pushes".
  - `pipelines/docs.md` delivery: already covers the docs launch.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` printed no errors. 24 `sibling-overlap` warnings stand:

- **Hub files:** `commands/manage.md` and `docs/guide.md` (ENG-180, 185, 186, 187, 193, 195) are both in `REPO.md` `hubFiles`. Their conflicts are mechanical and the rebase agent resolves them.
- **Named, not edited:** `commands/upgrade.md` (ENG-180, 183, 197, 202) and `commands/init.md` (ENG-183). Scope names them only to say they stay unchanged, so these are not real overlaps.
- **README.md:** ENG-180, 183, 193, 197, and 202 name README only as a search scope, not as an edit site. ENG-198 edits one sentence in the elided-agents paragraph.
- **agents/implementer.md, ENG-193 (needs_spec):** ENG-193 edits the acceptance-spec paragraph, and ENG-198 edits the corrective-pass text, a different section. Neither ticket is a same-pass sibling, so I added no Depends on. A conflict would be mechanical.

## Overlap

No open ticket deletes or replaces the code this ticket changes. ENG-207 already depends on ENG-198.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-198-standalone-behind-conflict-resolve.md
risk: standard
questions: 0
