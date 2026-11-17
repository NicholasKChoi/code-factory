# ENG-073 review 1

Verdict: REQUEST CHANGES
Branch: eng-073-allow-rules-prompt-called-scripts, tip b12e80be4ca091f613a5473551a330d907e7525e, base origin/main (one commit).

## Blocking findings

1. `tests/acceptance/test_allow_coverage.py:141` - test - `test_question_bot_is_allowed_for_start_only` claims `start` is allowed, but its assertions only check that six other subcommands are not covered. Delete the `question-bot.sh start *` rule (`scripts/allow.sh:54`) and this test still passes. It also checks only the `--with-prs` output, so a `question-bot.sh *` rule added under `--with-run` or `--with-merge` would pass it, although the ticket says no flag group allows those owner commands. It also re-runs `allow.sh` six times inside the loop.
   Direction: compute `rules = self.rules()` (every flag) once before the loop. First assert
   `self.assertEqual(problems(collect_calls("bash ${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh start x"), rules, {}), [])`.
   That fails when `scripts/allow.sh:54` is deleted or its subcommand changes: the value goes from `[]` to a one-item list. Then keep the subTest loop, asserting against `rules`. It fails when the rule is widened to `question-bot.sh *` in any group: the count goes from 1 to 0.

2. `commands/manage.md:1261` - contract (text) - the sentence lists "debug" among the agents ("any agent (tech-lead, rebase, babysitter, debug)"), but no agent is named debug. The agent that pushes is `debugger` (`agents/debugger.md:49`, `name: debugger`). The debug pipeline's own `push.sh <...> --delete debug/<id>` call (`pipelines/debug.md:30`) is run by the manager, not reported by any agent. As written, a denied manager-side `push.sh` in the debug pipeline does not lead to `--with-prs`, which the ticket's push.sh row asks for.
   Direction: replace the sentence beginning "When any agent" with exactly:
   "When the tech-lead, rebase, babysitter, or debugger agent reports `gh pr create` or `push.sh` denied, or the debug pipeline's own `push.sh` call is denied, do the same with `--with-prs`, which allows both."
   Facts kept: the four pushing roles (the "debug" entry is the defect, now debugger plus the pipeline's own call); `gh pr create` or `push.sh` denied; "do the same"; `--with-prs`; "which allows both".

## Spec gaps

None.

## Acceptance criteria

- Pre-existing tests keep their assertions: **pass**. The only change to a pre-existing structure is removing the five `EXEMPT` entries, which Scope calls for. `test_checkout.py` and `test_task_clones_migration.py` are untouched. The implementer's report records 326 passing acceptance tests; I did not run acceptance (role rule).
- No-flag output covers bare/argument `next.sh`, `fold-knowledge.sh`, `discovery.sh due|record`, and `question-bot.sh start`, with a test that fails if any is missing: **pass**. `test_base_rules_cover_the_prompt_scripts_and_push_needs_with_prs` asserts 6 parsed calls and an empty `problems` against the no-flag rules. Deleting any of `allow.sh:51-54` makes the list non-empty, and so does narrowing `discovery.sh *` to `due *`.
- `question-bot.sh` is allowed for `start` only, with a test showing `stop`/`install-service` uncovered: **pass, with the gap in finding 1**. The test shows six non-start subcommands uncovered by the `--with-prs` output. The rule itself is correctly scoped: `question-bot.sh start *`, with no other question-bot rule in any group.
- `push.sh` is covered only with `--with-prs`, and a test fails either way: **pass**. The test fails if base covers it (count 1 to 0) and if `--with-prs` does not (non-empty list).
- `EXEMPT` holds only uncovered, prompt-called scripts with accurate reasons, and the stale and coverage tests pass with all flags: **pass** by reading. `init-state.sh` and `allow.sh` remain and their reasons are unchanged and accurate. Every prompt call of the five scripts uses `bash ${CLAUDE_PLUGIN_ROOT}/scripts/<name>` with no prefix: manage.md:135, 415, 422, 721; discovery.md:20 via `D=`; tech-lead.md:87, rebase.md:40, babysitter.md:45 (after `&&`), debugger.md:49, debug.md:30. Each is covered by the new rules. The pass itself comes from the implementer's run.
- Re-running adds none: **pass**. `test_checkout.py` `test_allow_adds_a_checkout_rule_once` (no flags) and `test_allow_with_prs_and_merge_adds_gh_rules_once` (`--with-prs --with-merge`) assert `added 0 rule(s)` on the second run, which now includes every new rule. The implementer also checked it in a scratch repo.
- init.md Permissions and the manage.md denial paragraph say `--with-prs` also allows `push.sh`, and no doc says `--with-prs` allows only `gh pr create`: **pass** (init.md:167-172, manage.md:1261, allow.sh header). The agent list in manage.md is wrong; see finding 2.
- CHANGELOG `## Unreleased` entry names the new rules and puts `push.sh` under `--with-prs`: **pass**.
- No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents (commands/**): holds apart from finding 2. init.md's two bullets, the allow.sh header, and manage.md all agree on which rules are in base and which are in `--with-prs`. docs/guide.md, README.md, and the other prompts carry no permission list. upgrade.md's Permissions check only detects `gh pr merge` and `checks-evidence.sh`, and the ticket puts it out of scope.
- Merging stays gated (scripts/**, commands/manage.md): holds. No new `gh pr create`, `ready`, or `merge` call. `push.sh` pushes branches but opens nothing.
- Plugin paths stay portable: holds. Only `${CLAUDE_PLUGIN_ROOT}` forms were added.
- State upgrades are never skipped: not touched. No REPO.md field or state format change, and the ticket rules out a migration.

## Permission scope check (as asked)

- `next.sh *`, `fold-knowledge.sh *`: any arguments, as the ticket's table decides.
- `discovery.sh *`: the ticket allows "one rule covering both". The script has only `due` and `record`, and anything else exits with `unknown command` (`scripts/discovery.sh`, end of the heredoc), so `*` grants nothing beyond the two.
- `question-bot.sh start *`: only `start` (`case` arm at `scripts/question-bot.sh:220`). `stop`, `run`, `install-service`, `uninstall-service`, `status`, and `forget` stay unallowed in every group. manage.md always calls it with a board path (`start $PROJECT_DIR/QUESTIONS.md`).
- `push.sh *`: only inside `if $with_prs` (`allow.sh:63`), never in base. Its argument scope (any checkout dir, any `git push` args, `--delete` included) matches what the ticket accepts, and the header states it.

## Lint

`commands.lint` (bash -n, py_compile, shellcheck -S warning; shellcheck present) passed with exit 0 and no findings. `commands.unit`: 74 run, OK (21 skipped without discord.py).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- `CHANGELOG.md:7` "so it stays opt-in": before this change `push.sh` was not allowed in any group, so "stays" is loose; "so it is opt-in" is exact. "Rerun `allow.sh` to pick them up" picks up `push.sh` only with `--with-prs`; consider "Rerun `allow.sh` (with `--with-prs` for `push.sh`)". The entry also does not mention that manage now names `--with-prs` for a denied `push.sh`. Whole-entry reread against the whole diff: every clause it states is true at the tip. The rules, the group, and "drops the five exemptions" all match.
- `commands/init.md:171-172` says `push.sh` "passes any argument to `git push`, force-push included". The allow.sh header also names delete, and this is where the owner decides whether to grant the flag. Consider "force-push and branch deletion included".
- `tests/acceptance/test_allow_coverage.py:123` `printed()` re-implements `rules()` (line 119); `rules()` could be `return self.printed(*ALL_FLAGS)`.
- `fold-knowledge.sh *` accepts any directory, and the script moves files under `<dir>/projects/*` into `<dir>`, so the rule is not limited to the state dir. The ticket chose "any arguments"; noted for the owner's awareness only.

## Coverage

Reviewed: `scripts/allow.sh`, `tests/acceptance/test_allow_coverage.py` (whole file), `commands/init.md` Permissions, `commands/manage.md` (Load state denial bullets, Question board Bot, Mode `next`, Auto-merge denial paragraph), `CHANGELOG.md` entry, and the headers and dispatch of `next.sh`, `fold-knowledge.sh`, `discovery.sh`, `question-bot.sh`, and `push.sh`. Also read every prompt call site of the five scripts, the `allow.sh` tests in `test_checkout.py`, and `commands/upgrade.md` Permissions check. I ran no acceptance tests (role rule); acceptance coverage was judged by reading. The LSP tool was not available. The REPO.md Review checklist "Every diff", "Engine prompts", and "Scripts" sections were applied. No REPO.md field changed, so no reader or migration check applied.
