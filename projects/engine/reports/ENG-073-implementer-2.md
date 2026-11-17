# ENG-073 implementer 2 (Rework 1)

Branch eng-073-allow-rules-prompt-called-scripts, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-073-allow-rules-prompt-called-scripts. Not pushed. Prior tip b12e80be4ca091f613a5473551a330d907e7525e; new tip is in the status below.

Files:
- tests/acceptance/test_allow_coverage.py: test_question_bot_is_allowed_for_start_only computes `rules = self.rules()` (all flags) once, asserts `problems(start x) == []`, then loops the six other subcommands against `rules`, each must have 1 problem.
- commands/manage.md:1261: sentence replaced with the review's exact text.
- CHANGELOG.md: "stays opt-in" to "is opt-in"; added "`push.sh` is picked up only with `--with-prs`." The rest of the entry matches the diff.

Tests: acceptance `python3 -m unittest discover -s tests/acceptance`: 326 run, OK. Lint, build, codegen not rerun (no script or code changes; test file and docs only).

Mutation: deleted scripts/allow.sh:54 (`question-bot.sh start *`). test_question_bot_is_allowed_for_start_only failed on `self.assertEqual(problems(start, rules, {}), [])`. Two other tests also failed (base-rules and every-prompt-call). allow.sh restored from backup; `git diff` on it is empty.

Doc claims: manage.md:1261 is the review's exact text; changelog sentence matches allow.sh `if $with_prs` push.sh rule.

Status: needs_review
