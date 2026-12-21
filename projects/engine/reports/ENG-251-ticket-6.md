# ENG-251 re-spec 2 (ticket author)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-251-rebase-caller-action-lines.md

- Q218 (B): the mapping table splits exit 4 into `behind` and `other` rows, both `rebase-agent whole-stack`. A Scope paragraph defines the behind launch. It is the one-PR launch with `baseBranch` as parent, the PR's branch as child, and the script output, with no old tip; the agent derives the old tip as for a whole-stack launch without one. The lean deferral and the outcomes follow exit 3. The `behind:` result follows the outcome (`pushed`, `aborted`, `deferred`, `failed`), and manage.md's "failed = exit 1, 4, or any other" text is corrected. The manage.md exit 0 and 4 bullets are listed as sites to replace. `agents/rebase.md` gains the exit 4 case.
- Refusal cases (`awaiting_merge`, not DIRTY/BEHIND, unexpected tip): Scope requires the implementer to state in manage.md and `agents/rebase.md` that the agent pushes nothing, reports `failed`, and leaves the row untouched, with `awaiting_merge` named explicitly. A test row and criterion cover the `awaiting_merge` exit 4 (last stdout line is the action line; no push; no checkpoint change).
- Mechanical gap 2: the `bookkeeping` row keeps the Babysitting step for the reconcile caller, and not for the Auto-merge caller.
- `## Re-spec 2` appended. Lint: no errors. The sibling-overlap warnings (ENG-252 to 255) are on shared hub files, in different sections. The two review-only and code-search warnings are from criteria 6 and 7, prose and header-comment wording, as in the round-4 gate. Self-check not required (high risk).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-251-rebase-caller-action-lines.md
risk: high
questions: 0
