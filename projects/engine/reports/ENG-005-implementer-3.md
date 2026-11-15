ENG-005 rework (rebase) - branch eng-005-migration-005-task-clones, worktree .claude/code-factory/worktrees/eng-005-migration-005-task-clones.
Deleted the one line `self.assertNotIn("checkout.sh convert", header)` in tests/acceptance/test_checkout.py (ScratchDocsTest). Committed.
Lint OK; unit 71 OK (18 skipped); full acceptance 233 OK (1 expected failure). Ticket boxes ticked.
Edited existing test: test_checkout.py:ScratchDocsTest.test_header_documents_scratch_and_clean_with_the_closed_reason_list, assertion removed per Rework 1 item 3.
Status: needs_review
