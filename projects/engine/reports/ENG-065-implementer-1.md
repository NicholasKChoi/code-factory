# ENG-065 implementer report 1

- Branch eng-065-allow-coverage-acceptance-test, tip 05a389b4f35e08c32e24b5012fcbd9e51dafa6e9, base origin/main (b61eace).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-065-allow-coverage-acceptance-test

## Files
- tests/acceptance/test_allow_coverage.py: new. Collector, rule parser, exemption table, 13 tests.
- CHANGELOG.md: one Unreleased bullet.

## Tests
- 13 new tests pass. Full `commands.acceptance`: 324 tests OK. Lint (bash -n, py_compile, shellcheck) OK. `commands.unit` not run (bot tests, untouched).
- Invariants encoded: collector finds quoted, unquoted, shell-variable, wrapped-line (`bash\n  ${...}`), and python3 forms; subcommand-gated rules (serve.sh start/stop/status) match on subcommand, `locate.sh` rule is exact (no args); `timeout N`, `VAR=1`, `env` directly before `bash`/`python3` fails (same-line only, so a previous line's `F=$(...)` is not a prefix); unlisted script fails; exempt entries need a non-empty reason, and a stale entry (allowed, or not called) fails; every call in the base prompts is allowed or exempt.
- Bare mentions (no interpreter): only `commands/upgrade.md` prose mentions `upgrade-plan.sh` this way. Decision: a bare mention is not a call; it fails only when the script has no rule and no exemption.
- No pre-existing tests edited.

## Mutation checks (all undone, file restored by cmp)
- Drop prefix detection (`prefixed = False`): failed test_prefix_in_front_of_an_allowed_script_is_a_problem and test_flags_a_prefix_in_front_of_the_interpreter.
- Ignore subcommand in `covers`: failed test_gated_subcommand_is_matched_on_its_subcommand.
- Never report unlisted: failed test_unlisted_script_is_a_problem.
- Collector drops quoted form: first survived; strengthened test_finds_each_call_form to assert interp; now fails on [quoted.sh].
- Stale check ignoring "allowed": first survived; refactored to `stale_entries`, added test_allowed_or_uncalled_exempt_entry_is_stale; now fails.
- Prompt mutations (temp edits of manage.md and suite.md): `timeout 5` before the lock.sh call, `X=1` before the graph.sh call, an unlisted `newthing.sh` each failed test_every_prompt_call_is_allowed_or_exempt.

## Exempt table (each has a reason in the test)
- Gaps (called by prompts, allow.sh has no rule): next.sh, fold-knowledge.sh, question-bot.sh, discovery.sh, push.sh.
- By design: init-state.sh (interactive init only), allow.sh (edits owner permissions).
- state-version.sh and upgrade-plan.sh are already allowed on the base, so they are not exempt.
- drive-loop.sh is only mentioned as `scripts/drive-loop.sh` without `${CLAUDE_PLUGIN_ROOT}`, so it is not collected.

## Doc claims
- CHANGELOG bullet: the test checks every `bash`/`python3` call under the four dirs against the rules allow.sh prints with all flags; backed by `prompt_calls` and `problems` in the test.

## Out-of-scope findings (follow-up ticket candidates; allow.sh not changed)
- allow.sh has no rule for next.sh, fold-knowledge.sh, question-bot.sh, discovery.sh, push.sh, which commands/manage.md, pipelines/discovery.md, and agents (tech-lead, rebase, babysitter, debugger) call; a headless pass may prompt on them. Owner decides which to allow; push.sh and question-bot.sh are arguably deliberate.
- The main checkout's scripts/ and prompts at /home/choin/git/code-factory are behind origin/main (no state-version/upgrade-plan rules there); the test was built against the task checkout (origin/main).

## Other
- Unverified assumptions: none added. Pre-existing checks, no stages skipped (codegen/build unset).
- Status: needs_review
