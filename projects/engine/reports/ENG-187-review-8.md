# ENG-187 review 8

Full re-review of branch `eng-187-deny-background-agent-launches` at tip 77db254, base `origin/main` (587b5b3), in scratch `review-eng-187-deny-background-agent-launches`. One commit; diff: `scripts/agent-foreground-guard.sh` (new), `scripts/drive-loop.sh`, `tests/acceptance/test_agent_foreground_guard.py` (new), `tests/acceptance/test_drive_loop.py`, `commands/manage.md`, `docs/guide.md`.

## Blocking findings

None.

## Acceptance criteria

1. Regression test: pass. `DecisionTest.test_background_and_unset_flag_are_denied_and_false_is_allowed` covers true, absent, null, and string "false" (deny, reason checked for "run_in_background false") and false (no output). The implementer's Bug regression record shows it failing at base 587b5b3, where the script does not exist (deny rows fail in `assert_denied`, false row at :25 on exit 127).
2. Independent of `subagent_type`: pass. `test_decision_does_not_depend_on_subagent_type` loops over `implementer`, `code-factory:implementer`, `review`, `code-factory:ticket`, `general-purpose`, `Explore`, plus a payload with no `subagent_type`; the recorded fixed-set break (deny only implementer) fails at :55 and :61.
3. Fail open: pass. `FailOpenTest` rows: empty stdin, non-JSON, JSON array, no `tool_input`, `tool_input` not an object; each must exit 0 with empty stdout. Script: `json.load(...)["tool_input"]` inside `except (ValueError, KeyError, TypeError)` plus the `isinstance(tool_input, dict)` check (`scripts/agent-foreground-guard.sh:21-26`).
4. (respec 1) `drive-loop.sh` registers both hooks on every `run_claude` session: pass. `scripts/drive-loop.sh:244-252` builds one `Agent` matcher with both commands; `SessionLaunchTest.test_session_flags_and_env` compares `settings["hooks"]` to `session_hooks()` (both commands) over every `PLUGIN_LIST_CASES` row, including the rows with no other plugin enabled, so a value with only one hook fails.
5. (respec 2) Driver args carry neither hook: pass. `driver_args` (`drive-loop.sh:253`) is built from `settings_args`, not `session_settings`; `test_driver_env_and_claude_args` is unedited, its `want` is the base value, and `without_hook` (`test_drive_loop.py:991`) deletes the whole `hooks` key, so both hooks are removed before the session comparison.
6. (respec 2) Only `session_hooks()` changed among existing tests (the expected `--settings` hooks); no other assertion edited. `commands.lint` passes (run here, exit 0, shellcheck ran). `commands.acceptance`: not run by review (common.md Processes); the implementer reports 74 passes over the three affected files. Verdict on the lint part: pass; acceptance part: unverified by review, left to acceptance-test.
7. Docs: pass. `commands/manage.md:224-225` and `docs/guide.md:495` state that a loop session denies a non-foreground launch; both match `agent-foreground-guard.sh` and `session_settings`. No remaining doc says the rule is kept only by the manager's care.
8. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Rules agree across agents: holds. The foreground rule appears in manage.md Files (updated), and the other references to drive-pass launch groups (manage.md:236, :1235, :1294) and the background-shell CI wait (manage.md:2062-2075, a Bash call outside this hook) agree. No agent launches the `Agent` tool itself (grep of `agents/`). `pipelines/milestone.md:105` launches a scanner in the background, but only in the project stage, which runs outside a drive.
- Merging stays gated: holds; no gh pr create/ready/merge added.
- Plugin paths stay portable: holds. The hook path comes from `$plugin_root` in drive-loop.sh, and the prose names the script without a path.
- State upgrades are never skipped: not touched (no REPO.md field or state format change).

## Mutation record check

`mutation-items.sh <checkout> origin/main` prints `at 77db2548778f1e71ff31456f9c8cb40c1fa6e44a 600fb437179656b5`, the same as the implementer-7 record. No acceptance-test report exists. Every printed item (:25, :28, :30, :35, :44, :47, :49, :51, :54, :55, :56, :57, :59, :61, :65, :74, :75) has a row with a failing break on its own line. Rejected alternatives were run as working implementations: truthiness (`not flag`), `is not True`, and a fixed agent set.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- `tests/acceptance/test_agent_foreground_guard.py:24-31`: `assert_allowed` and `assert_denied` are copied unchanged from `test_agent_cap_guard.py:44-51`. The cap test already imports helpers from a sibling test (`from test_pass_context import ...`), so these two could be imported or shared. Two short methods, so I did not block on it.
- In the deny rows of the `is not True` break, the failure is raised by `json.loads` of empty stdout inside `assert_denied` (:29). The record cites :47 instead, the caller in the row. The row still fails on its denial check, so the record holds.
- `docs/guide.md:495` (about 170 characters) and `commands/manage.md:225` are longer than the roughly 100-column wrap around them. Cosmetic.
- `scripts/agent-foreground-guard.sh` is committed as mode 100644 while `agent-cap-guard.sh` is 100755. It is always invoked as `bash <path>`, and 12 other scripts are 100644, so this has no effect.
- A `manage discover` session (`drive-loop.sh:513`) also goes through `run_claude`, so its parallel scanner launches must set `run_in_background` false or take one deny round trip. That is the intended fail-safe, and manage.md Files states the rule for every loop session.

## Coverage

Reviewed all 6 changed files. For comparison I read `scripts/agent-cap-guard.sh`, `tests/acceptance/test_agent_cap_guard.py`, `drive-loop.sh` (`run_claude`, `run_driver`, settings build, `unfinished_agents` at :434), `test_drive_loop.py` (`session_hooks`, `without_hook`, `test_session_flags_and_env`, `test_driver_env_and_claude_args`), manage.md Files and Context cap, guide.md drive loop, and the background references in `pipelines/discovery.md` and `pipelines/milestone.md`. Checks applied:
- the REPO.md Review checklist: Every diff, Engine prompts, Scripts;
- every spec-checklist item;
- the scripts/** and tests/acceptance/** LESSONS entries.

Limits:
- No REVIEW.md exists.
- LSP was not used.
- The Claude Code hook behavior is listed in the ticket's Unverified assumptions: the stdin shape, that a deny reaches the model, and that two commands in one matcher both run. I did not verify it here.

## Verdict
verdict: APPROVE
tip: 77db2548778f1e71ff31456f9c8cb40c1fa6e44a
