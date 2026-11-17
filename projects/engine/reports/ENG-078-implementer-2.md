# ENG-078 implementer 2 (Rework 1)

Branch eng-078-auto-pull-main, tip 3b91b612737e18cc44889e0ac57c00b7c2a063f5, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-078-auto-pull-main. Status: needs_review.

Own-commit check: no origin/<branch> ref existed; tip unchanged by checkout.sh (787f2aa).

Files:
- scripts/pull-main.sh: guard git output assigned to variables first (marker path, status), fetch gets --no-auto-maintenance, header exit-status line lists git's nonzero status.
- commands/manage.md: appended the verbatim denied-call / nonzero-exit sentence after the pull-main.sh step.
- tests/acceptance/test_pull_main.py: new test_a_failing_git_guard_stops_the_script_without_pulling (corrupt .git/index; asserts nonzero non-2 exit, empty stdout, HEAD unchanged).

Doc claims: header "git's own nonzero status when a git command that guards the pull fails (a corrupt index, say)" - true via set -e on the variable assignments (test shows git status failure exits nonzero). manage.md sentence verbatim from ticket.

Mutation: reverted status guard to `[[ -z $(g status ...) ]]` (pull-main.sh ~line 44); new test failed at assertNotIn (returncode 0, "index file smaller than expected"). Restored.

Results: test_pull_main 18 pass; full commands.acceptance 357 pass; bash -n and shellcheck -S warning clean on scripts; py_compile ok. Unit/build/codegen not run (unit is bot tests, unaffected).
No pre-existing tests edited. No pinned outputs. No unverified assumptions added. Invariants: none apply.
Out-of-scope: none.
