# ENG-002 implementer 2 (Rework 1)

- Branch eng-002-acceptance-cases-lock-graph-discovery, tip 43dc2871f25352cab65d0a4bb00aff6caaf08904
- Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-002-acceptance-cases-lock-graph-discovery

## Fixes (all ticked)
- tests/acceptance/test_lock.py: "release of a missing lock" is now the first row of `cases` in `LockExitCodeTest.test_exit_codes`, so no lock exists when it runs.
- Final assertion replaced with `self.assertEqual(self.read_lock()["owner"], "alice")`.
- Full run: `python3 -m unittest discover -s tests/acceptance` -> Ran 60 tests, OK (expected failures=1; pre-existing expectedFailure).

## Mutation check
Deleted `os.path.exists(path) and ` at scripts/lock.sh:139; the row "release of a missing lock" failed with `AssertionError: 1 != 0`. Reverted with `git checkout scripts/lock.sh`; status clean apart from the test edit, now committed.

## Other
No docs or comments added. No scripts, fixture, or pre-existing tests changed. No out-of-scope findings.

Status: needs_review
