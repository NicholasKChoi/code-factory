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
| ENG-332 | Add board fields `digest` and `auto`, document them in the QUESTIONS.md template, and migrate boards | M8 | M8.6 | migrations | standard | | | eng-332-board-digest-auto-fields | 54a546307276a4932c7cd11c2e51d79ab3199165 | in_review | 1 | 457 | tickets/ENG-332-board-digest-auto-fields.md |
| ENG-330 | Add the write-access trust rule and route every issue reader through it | M8 | M8.1 | scripts | high | | | eng-330-trust-rule-issue-readers | d66c60ecd57ab20dc42676e54c80f0e02228160f | in_review | 1 | 456 | tickets/ENG-330-trust-rule-issue-readers.md |
| ENG-331 | Log every recorded answer and report acceptance rates per item class | M8 | M8.2 | bot | high | ENG-332,ENG-330 | | | | spec_ready | | | tickets/ENG-331-answer-log-record-answer-rate.md |
| ENG-333 | Batch quiet drive-end notices into one digest message | M8 | M8.5 | bot | high | | | eng-333-drive-notices-digest | bb95bf0df0bf21fd3f6f0dd0cf16b5f2057d6350 | in_review | | 458 | tickets/ENG-333-drive-notices-digest.md |
| ENG-334 | Read PR comments through ghapi.pages and keep only trusted authors | M8 | M8.1 | scripts | standard | ENG-330,ENG-331 | | | | spec_ready | | | tickets/ENG-334-pr-comments-trusted-authors.md |
| ENG-335 | Cap open triage questions, file the overflow as one digest, and make `triage.auto` a per-tag map | M8 | M8.4,M8.6,M8.3 | scripts | high | ENG-331,ENG-332 | | | | spec_ready | | | tickets/ENG-335-triage-cap-digest.md |
| ENG-336 | Auto-accept opted-in board items after a window, with a "Going with" line and an Override button | M8 | M8.3 | bot | high | ENG-331,ENG-332,ENG-333,ENG-335,ENG-334 | | | | spec_ready | | | tickets/ENG-336-auto-accept-going-with-override.md |
