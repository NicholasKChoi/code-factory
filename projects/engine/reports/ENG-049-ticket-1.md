# ENG-049 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-049-retro-pick-reconciles-open-prs.md

Summary: Bug, component commands, standalone, Risk high (changes the `next` pick and drive-pass order, a core control loop), about 40 lines of prose in commands/manage.md and pipelines/retro.md, no dependencies. Root cause: `next` step 2 has no pick for `in_review`/`awaiting_merge` standalone or docs rows, so both terminal `retro` branches win over the fallback `run`, and a non-`run` pick skips reconcile and Auto-merge. The fix is issue option 2: a terminal retro pick first runs `run` step 0 reconcile and Auto-merge, then ends on `milestone close`. Criteria cover the merged-row and On merge case, the unchanged no-open-PR and milestone-only cases, doc consistency across manage.md, retro.md and other statements, the Merging stays gated invariant, and a CHANGELOG entry.

Diagram: one Mermaid flowchart (read, act, record).
Open questions: none. I chose option 2 over option 1 because only it ends on `milestone close` as the issue's acceptance requires. Option 1 would never reach the retro while a PR waits on human review.
Overlap: none with open tickets (ENG-043 to ENG-047 touch other areas). No tests are possible, since the logic is prompt prose. No scratch checkout was made. The ticket passes ticket-lint.
