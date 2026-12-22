# ENG-306 implementer report 3

- Ticket: ENG-306 (Port retro-gather to Python)
- Branch: eng-306-port-retro-gather (new, base origin/main f04bd5d8268c5ed5bad76cb76831b33077750831)
- Tip: cb520952aa60634e8607682f3523d9266b27651c
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-306-port-retro-gather
- Commits: b0fc3042 model (passing on the live `.sh`), 94d6a4ce port + callers + `.sh` deleted, ca327a5c stdin test reads the pipe, cb520952 model input fix.

## Files touched

- `tests/acceptance/models/retro-gather.json`: new; `origin.commit` f04bd5d8 (the base tip), kind stateful, exits 0-4, states `fresh` and `gathered`, 87 transitions (all inputs total over both states).
- `tests/acceptance/test_retro_gather_model.py`: new `ModelCase`; each input builds its own checkpoint, graph, milestones, or board; queued checks on file effects are evaluated by both state predicates; overrides `_sh_path` to link the live `bot/` beside the archived scripts so the old `.sh` finds `board.py`.
- `scripts/retro-gather.py`: new; docstring is the old header with the script's own name changed; heredoc body unchanged in logic; scripts dir from `os.path.dirname(os.path.abspath(__file__))`, `sys.argv[1:]` as arguments, `die` prefix and `USAGE` name `.py`.
- `scripts/retro-gather.sh`: deleted.
- `agents/retro.md`, `commands/manage.md`, `pipelines/retro.md`, `references/manage/drive.md`: call lines now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.py" ...`, mentions renamed.
- `commands/upgrade.md`, `pipelines/discovery.md`, `pipelines/milestone.md`: name only.
- `templates/MILESTONES.md`, `templates/QUESTIONS.md`: comment wording (name only, no migration).
- `tests/acceptance/test_retro_gather.py`: switched to the `.py`; two new tests (`RunShapeTest`).

## Tests run

- `test_retro_gather` + `test_retro_gather_model` (both impls: `sh` from the archive at f04bd5d8, `py` live): 227 passed before the later two commits; after them `RunShapeTest` (2) and `-k trigger_opening` (4) pass.
- Model against the live `.sh` before any `.py` existed: 87 tests, OK (commit b0fc3042).
- Full acceptance suite `python3 scripts/test-parallel.py` at 94d6a4ce: `119/119 modules passed`. The two later commits touch only `test_retro_gather.py`'s new test and the model's `trigger-opening` input, re-run alone as above.
- `test_allow_coverage.py` 20 OK, `test_load_budget.py` 8 OK, `test_allow.py` 23 OK, `test_modelcheck.py` 35 OK, `bot/tests` OK (66 skipped, no discord.py), `python3 -m py_compile bot/*.py scripts/*.py tests/acceptance/*.py` OK, `bash scripts/migration-check.sh` no output.
- Invariants encoded: window start precedence and rejections, pin taken once and used for every read, SIGTERM exit 4 with no manifest, each exit code of every subcommand, QUESTIONS.md/checkpoint unchanged on keeps and failures, `record` keeps keys and drops `stateSha`, `board.py` exit 3 becomes keep, stdin that never ends does not hang, same result from another cwd.

## Pre-existing tests edited

- `test_retro_gather.py:RetroCase.setUp`: copies `retro-gather.py` instead of `.sh` (ticket Scope 3).
- `test_retro_gather.py:RetroCase.cmd`, `InterruptTest.test_term_stops_every_collector_and_writes_no_manifest`, `ReapTest.test_term_kills_no_reaped_collector`: run the `.py` under `sys.executable` (Scope 3).
- `test_retro_gather.py:UsageTest.test_usage_errors_exit_2_without_a_manifest`, `SubcommandUsageTest.test_usage_errors_exit_2`: the stderr name check is `retro-gather.py` (Scope 3).
- `test_retro_gather.py:AllowRuleTest.test_base_group_allows_retro_gather`: expects `Bash(python3 <scripts>/retro-gather.py *)` (Scope 3).
- No assertion otherwise changed.

## Doc claims

- `scripts/retro-gather.py` module docstring: the old header with `retro-gather.sh` replaced by `retro-gather.py`; every other sentence unchanged, true of the unchanged logic (acceptance runs of both impls through the model).
- `scripts/retro-gather.py:die`/`USAGE`: print `retro-gather.py:` and `usage: retro-gather.py ...`; checked by `UsageTest`, `SubcommandUsageTest`, and the model's `{script}` patterns.
- Prompt and template lines: only the name and `bash` to `python3` form of the call changed.
- Test comments in `test_retro_gather_model.py` module docstring describe the code below it (states, FAKE_GH, queued checks).

## Pinned outputs

None; the model patterns record what the `.sh` printed (archive impl passes every row).

## Mutation checks

`mutation-items.sh` run: `at cb520952aa60634e8607682f3523d9266b27651c 2c551edb614dee56`

The breaks ran at tip ca327a5c (the item lines and text are the same at the final tip; cb520952 changes only the model test, which `mutation-items.sh` does not itemize) in scratch `mutate-eng-306`; `tree-record.py` before and after the scratch: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (empty status listing) both times, identical. The scratch needed no provisioning (no dependencies, no codegen); the stdlib-only scripts ran as is. Breaks were run through a helper that edits the scratch file, runs the test, and resets with `git checkout -- <file>` plus `git diff --exit-code`.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_retro_gather.py:529 | scripts/retro-gather.py:185 die prefix `retro-gather.py:` to `retro-gather.sh:` | test_retro_gather.py:529 (bundle dir not empty row) |
| tests/acceptance/test_retro_gather.py:1151 | same break | test_retro_gather.py:1151 (due, trigger, handoff rows) |
| tests/acceptance/test_retro_gather.py:564 | scripts/retro-gather.py:196 drop `stdin=subprocess.DEVNULL` from `run`, so the cost collector reads the open pipe | test_retro_gather.py:577 |
| claim test_retro_gather.py:564 an open stdin pipe that never ends | same break (the cost hook reads stdin to the end) | test_retro_gather.py:577 |
| claim test_retro_gather.py:564 does not hang the run | same break, gather still running after TIMEOUT/2 | test_retro_gather.py:577 |
| tests/acceptance/test_retro_gather.py:577 | scripts/retro-gather.py:673 add `sys.exit(7)` after the manifest is printed | test_retro_gather.py:577 |
| tests/acceptance/test_retro_gather.py:578 | scripts/retro-gather.py:495 replace `return run(cmd)` with `raise Failed(3, "x\n")` | test_retro_gather.py:578 |
| tests/acceptance/test_retro_gather.py:580 | scripts/retro-gather.py:492 build the cost path from `os.path.abspath("drive-cost.py")` (cwd-relative) | test_retro_gather.py:587 |
| claim test_retro_gather.py:580 the working directory | same break | test_retro_gather.py:587 |
| claim test_retro_gather.py:580 does not change the result | scripts/retro-gather.py:985 `main` exits 1 when `.git` is not in the cwd | test_retro_gather.py:586 |
| tests/acceptance/test_retro_gather.py:586 | same `.git` break | test_retro_gather.py:586 |
| tests/acceptance/test_retro_gather.py:587 | the abspath break above (stdout differs by the cwd in the cost stderr) | test_retro_gather.py:587 |

Model breaks (not itemized by the tool, run with `-k test_py_<id>`; each fails its own transition):

| model input | break | failing line |
|-------------|-------|--------------|
| gather-sha-wins-over-state-sha | `key` prefers `stateSha` over `sha` (retro-gather.py checkpoint_window) | modelcheck.py:371 (exit 1 on the unresolvable stateSha) |
| gather-since-date-flag | `since_date = since_date or flags.get(...)` (checkpoint wins over the flag) | modelcheck.py:375 (`since-date` line) |
| gather-both-flags-skip-checkpoint | read the checkpoint always | modelcheck.py:371 |
| gather-pin-taken-once | `Repo.range` uses `HEAD` instead of the pin | modelcheck.py:381 (queued tickets/pin check) |
| gather-interrupted | `die(4, "interrupted...")` to `die(1, ...)` | modelcheck.py:371 |
| record-keeps-other-keys | drop `retro.pop("stateSha")` | modelcheck.py:381 (queued checkpoint check) |
| due-working-tree | drop `found.append("working tree")` | modelcheck.py:375 |
| handoff-keep-answered-late | `returncode == 3` to `== 99` | modelcheck.py:371 |
| handoff-keep-no-transition | `if answer or not found` to `if answer` | modelcheck.py:375 |
| trigger-opening | active milestone is the last section instead of the first not done | modelcheck.py:375 (found a gap in the first fixture; fixed by adding a done M3 in cb520952) |

`mutation-items.sh check <checkout> origin/main <this report>` at tip cb520952 printed no problem (only the notice that the JSON model file is not a recognized test file kind).

## Codegen, build, lint

- codegen, build: not set. lint (`commands.lint` parts): `py_compile` over `bot scripts tests/acceptance`, `test_allow_coverage.py`, `test_load_budget.py`, `migration-check.sh` pass; `bash -n`/`shellcheck` loops cover `scripts/*.sh`, none of which is touched. Unit (`bot/tests`) OK.
- No stage skipped, no acceptance spec added (the new tests are in the existing unit-style acceptance file).

## Invariant check

- Rules agree across agents: every call line and mention in `agents/`, `commands/`, `pipelines/`, `references/`, `templates/` names `retro-gather.py` (`grep retro-gather.sh` over the tree finds only `models/retro-gather.json` `origin.path`).
- Plugin paths stay portable: calls keep `${CLAUDE_PLUGIN_ROOT}`; `test_allow_coverage.py` passes.
- State upgrades: two template comments changed wording only; no migration.
- No owner answer is lost: `handoff` still reads via `board.py` `parse` and deletes through `board.py delete --unanswered`; the model checks QUESTIONS.md unchanged on every keep and failure.
- Merging stays gated: no PR calls beyond `gh pr list` and `pr-comments`.

## Unverified assumptions added

None. The model fakes `gh` (bin stub from `test_retro_gather.FAKE_GH`) and uses the real `drive-cost.py`, whose `--since` after `--until` exit (used by `gather-failed-cost`) is a real behavior of `scripts/drive-cost.py`.

## Defects fixed in code this ticket adds or changes

- The first stdin test could not fail (no collector read stdin): its cost hook now reads stdin; breaking `run` fails it.
- The first `trigger-opening` fixture could not tell "first section not done" from "last section": a done M3 follows the open M2.

## Out-of-scope findings

- The model needs `bot/` beside the archived `scripts/` for `handoff`; `Scratch.old_scripts` extracts only `scripts`. `test_retro_gather_model.py` links the live `bot/` in; a later port that needs another sibling dir hits the same gap (`tests/acceptance/fixture.py:_extract_scripts`).
- `drive-cost.py` exits 1 (`cannot list .../reports`) when the project has no `reports/` dir, so a gather in a fresh project reports `source cost failed`; behavior of the `.sh` kept.

## Verdict
verdict: needs_review
tip: cb520952aa60634e8607682f3523d9266b27651c
