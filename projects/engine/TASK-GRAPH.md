# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-258 | Lower MANAGE_LIMIT to 120000 | M6 | M6.1,M6.5 | | standard | ENG-246,ENG-247,ENG-248,ENG-249,ENG-250,ENG-251,ENG-252,ENG-253,ENG-254,ENG-255,ENG-256,ENG-257 | | | | discarded | | | tickets/ENG-258-lower-manage-limit-to-120000.md |
| ENG-323 | rebase.py gh failure cause line drops the joined fallback text | none | none | | standard | ENG-284,ENG-320 | | | | discarded | | | tickets/ENG-323-rebase-py-gh-cause-line.md |
| ENG-324 | Document rebase.py gh pr list failure cause | none | none | | low | ENG-323 | | | | discarded | | | tickets/ENG-324-document-rebase-py-gh-failure-cause.md |
| ENG-327 | Read a one-line `[a, b]` list in REPO.md `hubFiles` and `criticalPaths` | none | none | scripts | standard | | | eng-327-inline-hubfiles-list | 02f5d4116404a484c346383338cf8d336e22674b | integrated | 1 | 443 | tickets/ENG-327-inline-hubfiles-list.md |
| ENG-328 | Document hubFiles and criticalPaths in the guide | none | none | scripts | standard | ENG-327 | | eng-328-document-hubfiles-criticalpaths | 136c4d74bd439665efe51ccef5633d09a4b95f08 | in_review | | 444 | tickets/ENG-328-document-hubfiles-criticalpaths.md |
