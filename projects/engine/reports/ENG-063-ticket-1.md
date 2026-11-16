# ENG-063 ticket 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-063-simplify-skips-branch-below-update-task.md
Type Bug (prose only), standalone, component commands, Priority standard, Risk high (order of operations in the Batch gate control loop; adjacent invariants Rules agree across agents, Merging stays gated). LOC about 25. Lint: clean.

Chosen fix: simplify (manage.md Batch gate step 2) skips trimming any batch member with an update task above it, so the rebase that rewrites an update branch never runs. Smaller than teaching the rebase agent about stacks. An update task's own trim is an added commit and pushes fast-forward, so tech-lead's no-force push and the early stop stay unchanged (owner decision Q63 B). The ticket traces the push steps for an L/U update stack. ENG-060's re-check prose is out of scope and not shipped; the exit 4 stop stays documented in step 4 for its other causes.

Scope also covers fixing step 2's sentence about the rewrite, step 4's parenthetical about a simplify-rewritten branch, any stale tech-lead.md claim, a grep of other docs, and a CHANGELOG Unreleased entry.

Diagram: read/act/record flowchart (core control loop).
Open questions: none. Overlap: ENG-060 (withdrawn) touched the same step 4 prose; this ticket does not build on it.
Side effect for the owner to know: a skipped lower branch's trim is deferred, listed in simplify's report.
