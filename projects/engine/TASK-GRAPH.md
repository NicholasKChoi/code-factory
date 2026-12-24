# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-258 | Lower MANAGE_LIMIT to 120000 | M6 | M6.1,M6.5 | | standard | ENG-246,ENG-247,ENG-248,ENG-249,ENG-250,ENG-251,ENG-252,ENG-253,ENG-254,ENG-255,ENG-256,ENG-257 | | | | discarded | | | tickets/ENG-258-lower-manage-limit-to-120000.md |
| ENG-284 | Port rebase.sh to rebase.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268,ENG-273,ENG-281,ENG-283 | | eng-284-port-rebase | 6933ff67968ac6dd1f7fbaaee68942120436ae0d | integrated | | 401 | tickets/ENG-284-port-rebase.md |
| ENG-295 | Port init-state.sh to init-state.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-269 | | eng-295-port-init-state | 9ba6cfa6df642b3463fbd98a2b0bc5980d1325aa | integrated | 1 | 385 | tickets/ENG-295-port-init-state.md |
| ENG-304 | Port pull-main.sh to pull-main.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-269 | | eng-304-port-pull-main | 2ce4ad22e417e9c12621a3236bc7a53f9ca23e4f | integrated | 1 | 387 | tickets/ENG-304-port-pull-main.md |
| ENG-308 | CI lint covers ported Python scripts and only the frozen shell migrations | M7 | M7.4 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-269,ENG-270,ENG-271,ENG-272,ENG-273,ENG-274,ENG-275,ENG-276,ENG-277,ENG-278,ENG-279,ENG-280,ENG-281,ENG-283,ENG-284,ENG-285,ENG-286,ENG-287,ENG-288,ENG-289,ENG-290,ENG-291,ENG-292,ENG-293,ENG-294,ENG-295,ENG-296,ENG-297,ENG-298,ENG-299,ENG-300,ENG-301,ENG-302,ENG-303,ENG-304,ENG-305,ENG-306 | | eng-308-ci-lint-python | fa88391e24ad184d22dcd7318393008f8bf8dd91 | integrated | 3 | 403 | tickets/ENG-308-ci-lint-python.md |
| ENG-309 | Port drive-loop.sh to drive-loop.py (the last port) | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-265,ENG-266,ENG-267,ENG-268,ENG-269,ENG-270,ENG-271,ENG-289,ENG-290,ENG-291,ENG-292,ENG-293,ENG-307,ENG-308 | | eng-309-port-drive-loop | b3c9e21ddc2cc6d1495711328ad4f59df9e8e3ea | integrated | 1 | 405 | tickets/ENG-309-port-drive-loop.md |
| ENG-310 | Migration 021 prunes stale `.sh` allow rules; `allow --prune` | M7 | M7.3 | migrations | standard | ENG-309,ENG-267,ENG-268,ENG-297 | | eng-310-migration-021-prune | 192e98b1048ac60f070404e54f0d086921e0db13 | integrated | | 406 | tickets/ENG-310-migration-021-prune.md |
| ENG-317 | upgrade-plan fails closed on non-object lock line and unreadable migration | none | none | | low | ENG-281,ENG-283,ENG-284,ENG-285,ENG-287,ENG-288,ENG-290,ENG-292,ENG-295,ENG-302,ENG-304,ENG-305,ENG-308,ENG-309,ENG-310 | | eng-317-upgrade-plan-fail-closed | 5afb52fa02abe345125d6f2b3d47f4c3269308a5 | integrated | | 408 | tickets/ENG-317-upgrade-plan-fail-closed-on-unreadable-input.md |
| ENG-320 | Rebase an awaiting_merge PR whose Auto-merge squash failed on a conflict | none | none | | high | ENG-284,ENG-295,ENG-304,ENG-308,ENG-309,ENG-310,ENG-317 | | eng-320-rebase-awaiting-merge-failed | 28daecab52743335fda0d9578e2b6831c93b46a9 | in_review | | 409 | tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md |
| ENG-323 | rebase.py gh failure cause line drops the joined fallback text | none | none | | standard | ENG-284,ENG-320 | | | | spec_ready | | | tickets/ENG-323-rebase-py-gh-cause-line.md |
| ENG-324 | Document rebase.py gh pr list failure cause | none | none | | low | ENG-323 | | | | spec_ready | | | tickets/ENG-324-document-rebase-py-gh-failure-cause.md |
| ENG-325 | drive-loop parse_reset reads the date -d reset forms | none | none | | standard | ENG-310,ENG-317,ENG-320,ENG-324 | | | | spec_ready | | | tickets/ENG-325-drive-loop-parse-reset-date-d-forms.md |
