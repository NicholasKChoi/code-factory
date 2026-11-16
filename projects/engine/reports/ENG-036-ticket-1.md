# ENG-036 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-036-checkout-task-replay-local-commits-onto-moved-origin.md

Summary: Bug, component scripts, Milestone none, Risk high (changes the exit-4 contract of `checkout.sh task`
and a reconcile decision that rewrites local commits), about 60 LOC, no dependencies. Root cause:
`decide_reconcile` in scripts/checkout.sh exits 4 on any divergence with local-only commits, and rework
commits are always local-only, so a move of origin after them stalls the next `checkout.sh task` and makes
tech-lead's plain push non-fast-forward. Fix: replay local-only commits onto origin/<branch> (rebase; abort
and exit 4 on conflict, dirty tree, or untracked overwrite). Also fixes the untrue tech-lead.md step 3
sentence, adds a manager sync step before tech-lead, and the checkout.sh header. Criteria cover clean replay,
rewritten-origin replay, conflict abort leaving state untouched, existing guards, fail-closed git failure,
unchanged ff/reset/none, and doc statements.

Diagrams: state diagram of the reconcile decision.

Open question: owner - when the replay changes a tip after gates passed, must the gates re-run?

Overlap: none found with open tickets. ENG-011/ENG-034 touch the same tech-lead.md step 3 prose
(integrated); read at origin/main.

Lint: ticket-lint.py clean. No scratch checkout made.
