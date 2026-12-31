# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-258 | Lower MANAGE_LIMIT to 120000 | M6 | M6.1,M6.5 | | standard | ENG-246,ENG-247,ENG-248,ENG-249,ENG-250,ENG-251,ENG-252,ENG-253,ENG-254,ENG-255,ENG-256,ENG-257 | | | | discarded | | | tickets/ENG-258-lower-manage-limit-to-120000.md |
| ENG-310 | Migration 021 prunes stale `.sh` allow rules; `allow --prune` | M7 | M7.3 | migrations | standard | ENG-309,ENG-267,ENG-268,ENG-297 | | eng-310-migration-021-prune | 192e98b1048ac60f070404e54f0d086921e0db13 | integrated | | 406 | tickets/ENG-310-migration-021-prune.md |
| ENG-317 | upgrade-plan fails closed on non-object lock line and unreadable migration | none | none | | low | ENG-281,ENG-283,ENG-284,ENG-285,ENG-287,ENG-288,ENG-290,ENG-292,ENG-295,ENG-302,ENG-304,ENG-305,ENG-308,ENG-309,ENG-310 | | eng-317-upgrade-plan-fail-closed | 5afb52fa02abe345125d6f2b3d47f4c3269308a5 | integrated | | 408 | tickets/ENG-317-upgrade-plan-fail-closed-on-unreadable-input.md |
| ENG-320 | Rebase an awaiting_merge PR whose Auto-merge squash failed on a conflict | none | none | | high | ENG-284,ENG-295,ENG-304,ENG-308,ENG-309,ENG-310,ENG-317 | | eng-320-rebase-awaiting-merge-failed | 28daecab52743335fda0d9578e2b6831c93b46a9 | integrated | | 409 | tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md |
| ENG-323 | rebase.py gh failure cause line drops the joined fallback text | none | none | | standard | ENG-284,ENG-320 | | | | discarded | | | tickets/ENG-323-rebase-py-gh-cause-line.md |
| ENG-324 | Document rebase.py gh pr list failure cause | none | none | | low | ENG-323 | | | | discarded | | | tickets/ENG-324-document-rebase-py-gh-failure-cause.md |
| ENG-325 | drive-loop parse_reset reads the date -d reset forms | none | none | | standard | ENG-310,ENG-317,ENG-320 | | eng-325-parse-reset-date-d-forms | 938a4731408242cbe777433726269451d97a269b | in_review | | 433 | tickets/ENG-325-drive-loop-parse-reset-date-d-forms.md |
