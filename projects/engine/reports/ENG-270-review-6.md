# ENG-270 review 6

- Branch `eng-270-retire-wrappers`, tip `7112892dc9ddb8d8385dc51f775cf794408b881d`, base `origin/main` c4a1099 (merge-base equals origin/main; both models' `origin.commit` is c4a1099, the PR base, as the design's port rule requires).
- Full review (first review of this ticket). Scratch: `worktrees/review-eng-270-retire-wrappers`.
- Run by me: the `commands.lint` chain through `run.sh` (bash -n, py_compile, shellcheck, `test_allow_coverage.py`, `test_load_budget.py`, `migration-check.sh`). It exited 0. Also run: `mutation-items.sh check` over origin/main with `ENG-270-implementer-5.md`, which printed only the two model JSON skips ("unrecognized test file kind") and exited 0; `allow.py --print`; `plugin.script_cmd`; and `modelcheck.missing_models(BASE_NAMES, PLUGIN_ROOT)`.
- Not run: acceptance tests (the rules forbid it).

## Blocking findings

None.

## Acceptance criteria

1. pass. `models/next.json` has exits [0,1,2] and covers all five subcommand forms. The exit-1 transitions are no-args, empty-project, bad-checkpoint, bad-graph and bad-risk. The exit-2 transitions are missing-project, unknown-subcommand, wrong-count, bad-id, empty-agent, bad-agent and bad-count. It has both pick shapes: three lines, and four with `then:` (mergeable-pick and mergeable-lean). `models/design-ahead.json` has exits [0,1,2,3] and covers start, record, adopt (including held, exit 3), commit, five refusal kinds, bad-step, usage and bad-project. Every stderr line that names the script uses `{script}`. The implementer's record shows both impls passing (next 73 tests, design-ahead 121) and shows that each `.sh` prefix break fails the `py` tests.
2. pass. Both wrappers are deleted. `missing_models(BASE_NAMES, PLUGIN_ROOT)` returns `[]` (both names are in BASE_NAMES). `script_cmd` returns `[python3, .../next.py]` and `[python3, .../design-ahead.py]`. `allow.py --print` lists only the `.py` rule for each script.
3. pass. `drive-loop.sh:743/863/868` log `next.py`. `plugin_files` (`drive-loop.sh:160`) names `next.py`. `test_drive_loop.py` covers each piece:
   - 433-435: the skipped and stopped lines with the full `despite next.py pick run` text;
   - 468 and 493: `not run: next.py pick drained/wait`;
   - LITERAL at 1989: next.py removed ends with plugin-updated;
   - the copied root holds no `next.sh`, so a stale `next.sh` entry would end every loop.
4. pass. `drive-end.py` is not in the diff, and the drive-end fixtures keep the `next.sh` form. Grepping scripts/bot/hooks for `skipped next`, `not run:` and `despite next` finds no other reader of the three lines.
5. pass. Each check has a test:
   - `merge-message.sh:214-217` and `pr.sh:239-242` run `python3 .../next.py`.
   - `test_merge_message.py:340` and `test_pr.py:177` record the argv of a `next.py`-only stub.
   - `test_merge_message.py:348` checks both failure texts.
   - `test_pr.py:186` checks `unsaved (next.py exit <c>)` with c = 5 and c = 0.
   - `test_stale_body.py:133` checks the new `unsaved` text, and line 153 shows an old `next.sh` line still counted.
6. pass. `run-pass.py:468` names `next.py report`. `test_run_pass.py:883` runs the copied plugin's `next.py` and checks the `report ENG-7 review 2` argv, and `test_run_pass.py:896` checks the DriverError text.
7. pass (text checked by review). `git grep` over agents/, commands/, pipelines/, references/ and docs/ finds no `next.sh` or `design-ahead.sh`. Every prompt call line uses `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"` (`manage.md:207,211,560`, `questions.md:18,131`, `milestone.md:191`). `upgrade.md:58` names `next.py`.
8. pass. Each edit to a pre-existing test only changes a path, a stub (the `full_device_body` stub becomes `print(...)` because python3 now runs it), or a renamed message. `test_drive_loop.py:434` grew to the full stopped-line text, which criterion 3 requires.
9. pass on the record, not verified by me. The lint pieces, `test_allow_coverage.py` and `test_load_budget.py` pass in my run. bash -n and shellcheck are clean on the four shell scripts. The implementer's record covers the full `test-parallel.sh` run: 104/104 before the last two commits, which touch only tests, then the touched modules re-run. I may not run acceptance tests.
10. pass. See Invariants.

## Invariants touched

- Rules agree across agents: holds. Every statement of the call, the `pick:` log template, the design-ahead adopt line and the tech-lead `unsaved <next.py exit>` changed together. `verdict.py` reads `unsaved <int>` and does not depend on the name. `automerge.py`, `gate.py` and the `stale-body.sh` check match on `body rewrite unsaved`, not on the script name.
- Merging stays gated: holds. The diff adds no `gh pr` call.
- Plugin paths stay portable: holds. Every edited prompt call keeps `${CLAUDE_PLUGIN_ROOT}`, and the shell callers use `$plugin_root`, `$here` or `dirname BASH_SOURCE`.
- State upgrades are never skipped: not touched. There is no REPO.md field or state-format change. The allow rule for each `.py` is already installed by migration 020, and `allow` emits it always.

## Spec checklist

- Key surfaces: unchanged.
- Out of scope: respected. There is no new `.py`, `allow.*` is untouched, the frozen migrations are unedited (`019-design-ahead.md` keeps its prose), and the other scripts keep their names in messages.
- Open questions: none.
- Naming: fine.
- Engine invariants: covered above.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `tests/acceptance/test_pr.py:161` `BodyTest.counter_copy` duplicates `tests/acceptance/test_merge_message.py:324` `PrepareFailureTest.counter_copy`, and `PrCase` already inherits `MergeMessageCase`. Only the script path and `exist_ok` differ. They could share one helper on `MergeMessageCase`. The pr subTest loop reuses the copy dir, so the shared helper would have to copy from the plugin-relative path, not from `self.script` after the first copy. Only two blocks, so this is below the three-block rule.
- The `design-ahead` model's `unplanned`, `next-planned`, `all-done` and `bad-checkpoint` predicates ignore `design-ahead.json`, so a `record` from those states is not checked for what it writes. The test docstring says so, and the record path is checked from the lane states.
- `test_design_ahead_model.py:118` `lock_live` hard-codes `bash .../lock.sh`. That breaks when `lock` is ported, and that port will have to edit it.
- `drive-loop.sh:737` runs `python3` from PATH under the bot, as its other `.py` calls already do. The old wrapper also exec'd `python3` from PATH, so this is no regression.

## Coverage

- Reviewed: every file in `git diff origin/main...HEAD` (35 files), including both model JSONs and both model tests in full.
- Sibling and reader checks:
  - repo-wide grep for both names, migrations included: only prose in `019-design-ahead.md`;
  - readers of the drive-loop and unsaved lines in scripts/, bot/ and hooks/;
  - `fake_plugin` (`test_run_pass.py:859`) and `MergeMessageCase.setUp` (`test_merge_message.py:32`), for the stubs' isolation;
  - the `self.setUp()` per-row pattern, which matches `test_batch.py:190` and `test_rebase.py:130`.
- Commit messages are clean: no ids, PR numbers or process history.
- UI inspection: not applicable (`commands.preview` is empty, and the diff has no browser UI).
- Review checklist sections applied: Every diff, Engine prompts and Scripts. Bot, Hook and Shared code are not touched.
- Not reviewed: the acceptance runs themselves (not run, by rule).

## Verdict
verdict: APPROVE
tip: 7112892dc9ddb8d8385dc51f775cf794408b881d
