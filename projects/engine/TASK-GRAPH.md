# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-258 | Lower MANAGE_LIMIT to 120000 | M6 | M6.1,M6.5 | | standard | ENG-246,ENG-247,ENG-248,ENG-249,ENG-250,ENG-251,ENG-252,ENG-253,ENG-254,ENG-255,ENG-256,ENG-257 | | | | discarded | | | tickets/ENG-258-lower-manage-limit-to-120000.md |
| ENG-261 | Planner: rule inventory for hub-file refactor milestones | none | none | | standard | | | eng-261-planner-hub-file-rule-inventory | 2e1ee13d803d5503621b362dcd73ea77582cdcd1 | integrated | | 348 | tickets/ENG-261-planner-hub-file-rule-inventory.md |
| ENG-263 | guide.md Load budget covers every cap | none | none | | standard | ENG-261 | | eng-263-guide-load-budget-caps | a533fe788e7a477f7a5c8ef3deb697bbcc96becf | in_review | | 350 | tickets/ENG-263-guide-load-budget-caps.md |
