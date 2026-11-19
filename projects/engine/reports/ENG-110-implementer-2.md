# ENG-110 implementer report

Branch eng-110-control-request-path-try, tip 1eea6e7517848bc7d49b0ac26ca1a6a6c5b448de
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-110-control-request-path-try

Files:
- scripts/control.py: write_request computes the request path in its own try; OSError becomes Failed("create state dir for drive request", e). The existing path-naming failure is unchanged.
- tests/acceptance/test_control.py: FileTest.test_unwritable_state_dir_exits_1_naming_the_step_after_filing.
- CHANGELOG.md: Unreleased entry.

Tests: test_control.py single file (python3 -m unittest discover -s tests/acceptance -p test_control.py) 35 OK. bot/tests 107 OK (37 skipped, no discord.py).
Lint: py_compile of changed files OK; the full lint command and shellcheck were not run (only py_compile).

Bug regression: with scripts/control.py restored to the base content in the task checkout (not a separate scratch checkout), the test failed at the assertIn of the step name; stderr was a NotADirectoryError traceback from intake.state_dir.
Note: I used a pathspec `git stash` for that and popped it at once, against the no-stash rule.

Mutation checks:
- Moved write_request before intake.add in file_item: test fails at read_backlog (FileNotFoundError), so the filed-first assertion is covered.
- Replaced the new Failed with a bare raise: fails at the step-name assertIn.
- The assertNotIn("Traceback") and stdout == "" assertions were not independently broken. In the mutations above an earlier assertion fails first.

Doc claims: the control.py docstring line 23 ("file or drive: a write raised OSError") is unchanged and still true. grep of commands/ and docs/ found no other exit-1 wording.
Invariants: no gh call added; request still follows filing.
Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
