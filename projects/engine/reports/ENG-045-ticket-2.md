# ENG-045 ticket re-spec 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-045-agent-task-sync-own-commit-check.md

Summary: "Give agents that sync a task checkout the own-commit check", Chore, component agents, Milestone none, Priority medium (allowed by the template), Risk standard, ~50 lines of prompt text, no dependencies. Read at origin/main 4e8a59d. All four spec-gate gaps folded in:
1. New skip, grounded in `scripts/checkout.sh` `cmd_task`/`guard_replay`: no pre-call record or check when the checkout did not exist, or held no `origin/<branch>` before the call (guard_replay exits 4 with empty `prev`, so no replay is possible). A list command can only fail the check when `origin/<branch>` existed. Criterion 2 covers this.
2. Split stated: references/common.md Checkouts holds the pre-call record, list pipeline (moved), compare rule, generic skips, and the patch-id context-line note. manage.md Batch gate step 1 keeps only the recorded-head skip, the human-stop/Needs you, and dependents leaving the batch. Step 4 points at the same definition. Criteria 4-5 cover this.
3. Criterion 3 is now a search you can run: the pipeline appears in common.md and in no file under agents/ or commands/. At base it appears only in commands/manage.md, which matches the Scope move.
4. Criterion 1 names implementer.md and docs.md, and says acceptance-test.md and debugger.md have no diff.
Spec-gate notes also folded in: `blocked` is reported like the non-zero-exit stop and names the branch, the pre-call tip, and the cause. tech-lead.md push step is to be confirmed still accurate.

Checks: `git grep "patch-id --stable"` at base finds only manage.md. No doc says "only the manager" checks own commits (the one "Only the manager" hit in common.md is about TASK-GRAPH.md). ticket-lint exits 0.

Diagrams: none (single component, outside the core control loop).
Open questions: none.
Overlap: none found with other tickets. The BACKLOG items on stacked-case replay and the guard_replay message stay out of scope.
Scratch checkout: not used.
