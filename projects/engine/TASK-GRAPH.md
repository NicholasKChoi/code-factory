# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-001 | Acceptance harness fixture with init-state and locate cases | M1 | M1.1,M1.2 | scripts | standard | | | eng-001-acceptance-harness-fixture | 57840cb6498b852970325e25103357529acea6e6 | integrated | 1 | 30 | tickets/ENG-001-acceptance-harness-fixture.md |
| ENG-002 | Acceptance cases for lock, graph, and discovery | M1 | M1.2 | scripts | standard | ENG-001 | | | | spec_ready | | | tickets/ENG-002-acceptance-cases-lock-graph-discovery.md |
| ENG-003 | checkout.sh task, fetch, remove, and the clone model | M1 | M1.3,M1.2 | scripts | high | ENG-001 | | | | spec_ready | | | tickets/ENG-003-checkout-sh-task-fetch-remove.md |
| ENG-004 | checkout.sh scratch checkouts and clean | M1 | M1.4,M1.2 | scripts | high | ENG-003 | | | | spec_ready | | | tickets/ENG-004-checkout-sh-scratch-and-clean.md |
| ENG-005 | Migration 005: convert task worktrees to clones | M1 | M1.5,M1.2 | scripts | high | ENG-003 | | | | spec_ready | | | tickets/ENG-005-migration-005-task-clones.md |
| ENG-006 | Rewrite every checkout statement in agents, commands, pipelines, references, docs | M1 | M1.4,M1.3 | agents | high | ENG-003,ENG-004,ENG-005 | | | | spec_ready | | | tickets/ENG-006-rewrite-checkout-statements.md |
