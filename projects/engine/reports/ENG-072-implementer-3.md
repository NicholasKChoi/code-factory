# ENG-072 implementer 3 (Rework 2)

- Branch eng-072-needs-spec-routing-latest-reports, tip 35d1a7f18912c66a04e6e6f22654d4f79760dc5e (on 568b3fa), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-072-needs-spec-routing-latest-reports. Nothing pushed.
- Files: tests/acceptance/test_next.py:177, gaps-table row now uses `ENG-1-2-spec-gate-9.md` (want unchanged: `ENG-1-spec-gate-2.md`). Row at :139 untouched.
- Tests: test_next.py 21 OK.
- Mutation: next.sh:80 loosened to `%s(?:-[^-]+)*?-([a-z][a-z-]*)-(\d+)\.md`. Failed: gaps row "longer id with the id as a - prefix" (got ENG-1-2-spec-gate-9.md, want ENG-1-spec-gate-2.md); also the :139 report row (got ENG-1-ticket-10.md). 21 tests, failures=2. Undone (next.sh restored, git status shows only the test file); suite OK again.
- Pre-existing tests edited: only the row above, per Rework 2.
- CHANGELOG reread against diff: entry unchanged and still accurate (test-text change only).
- Doc claims added: none. Codegen/build/lint: not rerun (test-text only; test_next.py passes).
- Invariants: unchanged. Unverified assumptions added: none. Out-of-scope: none.
- Status: needs_review
