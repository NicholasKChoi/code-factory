# ENG-002 implementer-3 (Rework 2)

- Branch eng-002-acceptance-cases-lock-graph-discovery, tip e408d1a5cf64615fe44ea9e2872e8ebf5bbc1bb6, worktree /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-002-acceptance-cases-lock-graph-discovery
- Touched: tests/acceptance/test_discovery.py: added row ("older issue", {"stdout": "3"}) to the subtest tuple in test_standalone_not_early_for_an_older_issue_or_failing_gh (issue=5 recorded, gh prints 3, expects (1, [])).
- Mutation: scripts/discovery.sh:55 `> mark` -> `!= mark`; full suite failed (60 run, 1 failure) at that test's `assertEqual(self.due(), (1, []))` with (0, ['standalone']). Reverted via git checkout; scripts/ clean.
- Re-run `python3 -m unittest discover -s tests/acceptance`: 60 tests, OK (expected failures=1, the pre-existing recorded one).
- Pre-existing tests edited: none changed in assertion; only the added row.
- Codegen/build/lint: none set for this test-only change; py_compile not re-run (one-line edit, module imports fine).
- Doc claims added: none.
- Out-of-scope findings: none new.
- Status: needs_review
