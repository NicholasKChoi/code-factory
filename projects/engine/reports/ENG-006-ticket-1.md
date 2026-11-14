# ENG-006 ticket author report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-006-rewrite-checkout-statements.md` (ticket-lint clean).

Summary: "Rewrite every checkout statement in the prompts and docs for clone-based checkouts". Chore, M1, component agents (also commands, pipelines, references, docs), Risk high (Rules-agree-across-agents invariant: all statements change in one ticket). About 150 changed prompt lines across ~20 files, no code. Depends on ENG-003, ENG-004, ENG-005. Covers M1.4 (prompts) and M1.3 (statements). Scope is 15 numbered items, one per file or file group, each naming the statement that becomes untrue (found by grepping `worktree`, `.git/worktrees`, `stay local` at origin/main d0b15a2). The design's Q5 (acceptance-test `fetch` of the dependency) and Q6 (tech-lead plain push, no new rework-push step) answers are folded in as rules. Criteria: the `git worktree (add|remove|prune)` grep is empty (it finds 15 matches at base; init.md's `git worktree move` is not matched and stays), common.md `Checkouts` section, names table agreement across manage.md and agents, implementer/docs/acceptance-test/tech-lead rules, simplify rebase-up order and SHA check, manage.md clean/remove lifecycle, ticket/spec-gate dependency reads, guide.md and init.md wording, checkout.sh forms match the merged usage header, portable script paths, file-set limit, CHANGELOG.

Diagrams: a Mermaid flowchart (crosses components) and a state diagram of the checkout lifecycle (core control path).

Open questions: none.

Author decisions worth a glance:
- Failure handling for exit 3 (and other non-zero) in agents other than acceptance-test is not set by the design. The ticket says each agent reports its existing blocked/BLOCKER verdict with the script's message. Say so if a different rule is wanted.
- The ticket removes tech-lead's `origin/<branch>` diffs (they do not exist before the push) in favor of local names in its scratch; this follows the design row.
- The pipeline `debug` confirm step: remote delete stays, local branch goes with `checkout.sh remove` of `debug/<id>`; wording left to the implementer.

Overlap: none with open tickets. ENG-005 owns the `templates/REPO.md` comment; this ticket leaves it. ENG-006 reads the merged `scripts/checkout.sh` header, and says the header wins over the design if they disagree.

Out of scope, for BACKLOG: `agents/babysitter.md` stages with `git add -A` (the babysit clone is not the main checkout, and a codegen fix may add new files, so it needs explicit paths); who pushes a rework commit to an already-open PR (design Q6).
