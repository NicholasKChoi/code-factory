# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-247 | Batch gate steps 2 to 4 as routing tables | M6 | M6.2,M6.6 | | standard | | | eng-247-batch-gate-routing-tables | de4dc6c4747a99701e5ae3c983271e00a81beaaa | integrated | | 337 | tickets/ENG-247-batch-gate-steps-2-4-routing-tables.md |
| ENG-249 | Drive, next, and Checkouts sections point to script headers | M6 | M6.6 | | standard | | | eng-249-manage-drive-next-checkouts-pointers | 05c702bec38085f6f34de55ceee0e3d67cc615ad | integrated | 2 | 340 | tickets/ENG-249-manage-drive-next-checkouts-pointers.md |
| ENG-248 | Load-state sections point to script headers | M6 | M6.6 | | standard | | | eng-248-manage-load-state-pointers | 93f7ef76e1abaabcf8cdc91fe1937bdf2082a9ed | integrated | 1 | 339 | tickets/ENG-248-manage-load-state-script-pointers.md |
| ENG-246 | state.py: one reader of the graph, checkpoint, and run logs | M6 | M6.2,M6.5 | | standard | | | eng-246-state-py-shared-state-reader | 2633aa09a09f8bd47e93a848b1b9939a4793fb34 | integrated | 2 | 338 | tickets/ENG-246-state-py-shared-state-reader.md |
| ENG-251 | rebase.sh --caller prints the next action and records pushed heads | M6 | M6.3,M6.5 | | high | ENG-246,ENG-250 | | | | integrated | | | tickets/ENG-251-rebase-caller-action-lines.md |
| ENG-254 | rework.py writes the Rework section for the manager and the driver | M6 | M6.6,M6.5 | | standard | ENG-246 | | eng-254-rework-py-append | eb1327be7a03c33d477d34c80efd0c7f208bb4e2 | integrated | 1 | 341 | tickets/ENG-254-rework-py-append.md |
| ENG-252 | merge.sh qualify and open decide Auto-merge qualification | M6 | M6.3,M6.5 | | high | ENG-246 | | eng-252-merge-qualify-open-automerge-py | 3b45cd9db0b0ed87f48111c37b590cfd27414b4a | integrated | | 346 | tickets/ENG-252-merge-qualify-open-automerge-py.md |
| ENG-250 | batch.py decides Batch gate step 1 | M6 | M6.2,M6.5 | | high | ENG-246,ENG-247 | | eng-250-batch-py-batch-gate-step-1 | 3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43 | integrated | | 343 | tickets/ENG-250-batch-py-batch-gate-step-1.md |
| ENG-255 | model.py, gate-skip.py, runlog.py decide model, acceptance skip, run log | M6 | M6.6,M6.5 | | high | ENG-246 | | eng-255-model-gate-skip-runlog-scripts | 44a61a5414d1c122d04001224fca59540ab455c8 | integrated | 1 | 344 | tickets/ENG-255-model-gate-skip-runlog-scripts.md |
| ENG-253 | backlog.py matches findings, reads tags, writes the triage line | M6 | M6.4,M6.5 | | standard | ENG-246 | | eng-253-backlog-py-match-tag-tally | 682f98be393e85d0bcb4c88a4a92e52ab7dfb754 | integrated | 1 | 342 | tickets/ENG-253-backlog-py-match-tag-tally.md |
| ENG-256 | Auto-merge callers call merge.sh qualify and open | M6 | M6.3,M6.6 | | high | ENG-252,ENG-257 | | | | integrated | | | tickets/ENG-256-manage-callers-call-merge-qualify-open.md |
| ENG-257 | reconcile.py does run step 0 bookkeeping and the behind dedupe | M6 | M6.6,M6.5 | | high | ENG-246,ENG-251 | | | | integrated | | | tickets/ENG-257-reconcile-py-run-step-0-and-behind-dedupe.md |
| ENG-258 | Lower MANAGE_LIMIT to 120000 | M6 | M6.1,M6.5 | | standard | ENG-246,ENG-247,ENG-248,ENG-249,ENG-250,ENG-251,ENG-252,ENG-253,ENG-254,ENG-255,ENG-256,ENG-257 | | | | discarded | | | tickets/ENG-258-lower-manage-limit-to-120000.md |
| ENG-018 | Correct the REPO.md "CI behavior" section | none | none | templates | low | | | | | draft | | | tickets/ENG-018-repo-md-ci-behavior.md |
| ENG-019 | Add scripts/checkout.sh to REPO.md criticalPaths | none | none | scripts | low | | | | | draft | | | tickets/ENG-019-checkout-sh-critical-path.md |
| ENG-261 | Planner: rule inventory for hub-file refactor milestones | none | none | | standard | | | eng-261-planner-hub-file-rule-inventory | 2e1ee13d803d5503621b362dcd73ea77582cdcd1 | in_review | | 348 | tickets/ENG-261-planner-hub-file-rule-inventory.md |
