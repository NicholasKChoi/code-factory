# ENG-073 implementer report 1

Status: needs_review
Branch: eng-073-allow-rules-prompt-called-scripts, tip b12e80be4ca091f613a5473551a330d907e7525e
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-073-allow-rules-prompt-called-scripts

## Files
- scripts/allow.sh: base rules for `next.sh *`, `fold-knowledge.sh *`, `discovery.sh *`, `question-bot.sh start *`; `push.sh *` under `--with-prs`; header updated (new names sit before the first `--with-run` mention after "Always allowed:").
- tests/acceptance/test_allow_coverage.py: removed the five gap EXEMPT entries (init-state.sh, allow.sh kept); added a base-vs-`--with-prs` coverage test (bare and argument `next.sh`, `fold-knowledge.sh`, `discovery.sh due`/`record`, `question-bot.sh start`; `push.sh` uncovered by base, covered by `--with-prs`) and a `question-bot.sh` start-only test (stop, status, forget, install-service, uninstall-service, run uncovered).
- commands/init.md: base and `--with-prs` bullets.
- commands/manage.md: denial paragraph now says any agent (tech-lead, rebase, babysitter, debug) reporting `gh pr create` or `push.sh` denied gets `--with-prs`, which allows both.
- CHANGELOG.md: one Unreleased entry.

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 326 run, all pass (test_checkout / test_task_clones_migration assertions untouched).
- Scratch repo under /tmp: `allow.sh --with-prs` added 21 rules including the four base rules, `gh pr create`, and `push.sh`; rerun printed `added 0 rule(s)`.
- `bash -n` and `shellcheck -S warning` on allow.sh clean; py_compile on the test file clean. The full `lint` and `unit` commands were not run (only these checks).

## Pre-existing tests edited
None. Only EXEMPT table entries were removed, as the ticket scoped.

## Doc claims
- allow.sh header: "--with-prs allows `gh pr create` ... and push.sh, which pushes branches and passes any argument to `git push` (so it can force-push or delete)." True per the `push.sh *` rule under `with_prs`.
- init.md: base bullet lists `next.sh`, `fold-knowledge.sh`, `discovery.sh`, `question-bot.sh start`; `--with-prs` bullet says push.sh "passes any argument to `git push`, force-push included". Matches the rules.
- manage.md: "which allows both" matches the `with_prs` rules.

## Mutation checks
- allow.sh rule `question-bot.sh start *` changed to `question-bot.sh *`: `test_question_bot_is_allowed_for_start_only [stop]` failed (`0 != 1`). Undone.
- Dropped `push.sh` from the `--with-prs` rules: `test_base_rules_cover_the_prompt_scripts_and_push_needs_with_prs` failed ("bash push.sh: no allow.sh rule matches") and `test_every_prompt_call_is_allowed_or_exempt` failed. Undone.
- Not mutated: pushing `push.sh` into base. The `problems(push, base) == 1` assertion would catch it, but I did not run that break.
- Incident: my first undo used `git checkout`, which reverted my then-unstaged allow.sh edits. I reapplied them, staged them, and mutated against the staged copy. The final diff is intact.

## Invariants
No INVARIANTS.md entries apply (ticket says none).

## Unverified assumptions added
None beyond the ticket's. The coverage test checks rule text against prompt text, not the permission checker.

## Out-of-scope findings
None.
