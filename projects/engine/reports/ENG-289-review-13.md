# ENG-289 review 13

- Ticket: `tickets/ENG-289-port-lock.md` (Port lock.sh to lock.py), Type Feature, risk high.
- Branch `eng-289-port-lock`, tip `9ba79e6f0cc2d4b37f1582861b3dde77eafcbb10`. First review of this ticket, so this is a full review, not delta mode.
- Diff: `git diff origin/main...HEAD`, merge base `5351180519d178bd78d64707de780835537982d9`. `origin/main` is now at `87df98d`. The two commits since the merge base do not touch `scripts/lock.sh` or any `lock.sh`/`lock.py` text. So `origin.commit` = `5351180` is still the right archived source.
- Scratch: `worktrees/review-eng-289-port-lock`.

## Blocking findings

1. `scripts/design-ahead.py:191,194,198` - test - criterion 83 fails for design-ahead. Criterion 83 requires each "message another script prints about a failed lock call names `lock.py` ... each case asserted by the test of the script that prints it", and it lists design-ahead. No test in `tests/acceptance/test_design_ahead.py` or `test_design_ahead_model.py` asserts `lock.py status failed` (grep for `status failed` and `lock.py status` finds only call sites). If `design-ahead.py:194` goes back to the base spelling `"lock.sh status failed: %s"`, the whole suite still passes. Direction: add an `AdoptTest` case to `test_design_ahead.py`. It records `M2` first (`self.ok("record", "M2", "1 design")`, so `adopt` reaches `lane_holder`). Then it runs `adopt M2` with `XDG_STATE_HOME` under a regular file, as `test_control.py:195-199` does, so `lock.py status` exits 1 on the state dir. Assert exit 1 and that stderr contains `lock.py status failed`. The break it must fail on: `scripts/design-ahead.py:194` `"lock.py status failed: %s"` -> `"lock.sh status failed: %s"`. Before the break stderr holds `lock.py status failed: ...`; after it, `lock.sh status failed: ...`.
2. `bot/run.py:218,226` - test - criterion 83 fails for the bot log lines. `bot/tests/test_discord.py:1083` (`test_a_failed_lock_read_does_not_hold_the_request_back`) wraps each row in `assertLogs("code-factory-bot", "WARNING")` but never reads the message. If `bot/run.py:218` reverts to `"lock.sh status failed for %s ..."`, or `:226` reverts to `"lock.sh yield-requested failed for %s ..."`, the test still passes. Direction: bind the context (`... self.assertLogs("code-factory-bot", "WARNING") as logs:`). For the three status rows (`status exits 1`, `not JSON`, `not a lock record`), assert some `logs.output` entry contains `lock.py status failed for `. For the `yield-requested exits 2` row, assert one contains `lock.py yield-requested failed for `. The breaks it must fail on: `bot/run.py:218` `"lock.py status failed for"` -> `"lock.sh status failed for"` (fails the three status rows) and `bot/run.py:226` `"lock.py yield-requested failed for"` -> `"lock.sh yield-requested failed for"` (fails the yield row). These cases run only where discord.py is installed (CI), so record the mutation run there or state why it could not run locally.

## Acceptance criteria

| # | criterion | verdict | evidence |
|---|---|---|---|
| 74 | model loads, covers subcommands and exits, passes on both impls, and mutations fail it | pass | `models/lock.json`: 7 states, 27 inputs, exits 0/1/2/3/128, 117 transitions. `origin.commit` = merge base `5351180`, and `lock.sh` is unchanged up to `origin/main`. The implementer's criterion breaks (NOT HELD exit, HELD line, release of a lapsed lock) each fail a `test_py_*` transition. |
| 75 | exits, stdout, and stderr match the `.sh` apart from the name | pass | I read `lock.py` against the archived `lock.sh` line by line (arg and lane parsing, positive_int, yield_file, the wait loop, the design-lane check, code-repo, mutex, the heredoc body). My probe ran 24 extra edge inputs through both scripts (empty or leading-zero timeout and poll, empty, spaced, or negative lease, lane release, renew, and status, a late `--force`, `--force` as the mode, missing-parent paths, an empty owner var, a drive pass waiting on a drive holder). Exit and stdout were equal in every case; the only differences were temp-dir hashes. `test_lock.py` diff: name changes only, plus the counter and the signal table. |
| 76 | `--wait` attempt rule, counted from outside the waiter; yield cleanup; signal codes | pass | `count_attempts` (`test_lock.py:338`) is a `sitecustomize` argv log. Counts: free 1 (T:395), timeout 0 gives 1 (T:405), held at once gives 1 (T:414 table), deadline gives 2 (T:365), final attempt acquires (T:407). Signal table T:470 covers 143/130/129. The implementer's in-process-retry and skipped-final-attempt breaks fail these. |
| 77 | mutex excludes flock(2) holders: the archived sh in its critical section, and a direct flock | pass | `MixedMutexTest` (T:620, T:643). The python3 shim stalls the old script after `flock 8`. Under the `lockf` and `manager.mutex2` breaks, T:603 fails. `test_other_calls_run_while_waiting` still passes. |
| 78 | state-file compatibility both ways; lock, lane, and yield names match through a symlink | pass | `OldStateFileTest` (T:659, T:675), with the realpath -> abspath breaks recorded. |
| 79 | unusable mutex and bad lease: `.sh` exit and stdout, stderr naming the path or variable | pass | Model `mutex-broken` exit 1, `bad-lease` exit 1. `lock.py:261` and `:278` messages. T:534 checks the `manager.mutex` substring and the stop after one attempt. |
| 80 | code-repo as a subprocess: argv, output in `repo`, failure passes through | pass | `CodeRepoCallTest` (T:701). The model's `no-repo` input pins exit 128. |
| 81 | allow coverage and load budget pass; no `lock.sh` named as a call or source | pass | I ran `commands.lint` in full: rc 0 (allow coverage 20 OK, load budget 8 OK). `git grep 'lock\.sh'` outside migrations leaves only the allowed sites listed in Coverage. |
| 82 | agent-phase and upgrade-plan call `lock.py`; their tests pass with name changes only | pass | `agent-phase.sh:41` and `upgrade-plan.sh:39` call `lock.py`. `test_upgrade_plan.py:189` asserts `lock.py status`. Diffs are names only. |
| 83 | failed-lock messages name `lock.py`, each asserted by its script's test; readers accept both spellings | **fail** | Asserted for control (:202, :643), drive-end (:249, :258), and upgrade-plan (:189). Not asserted for design-ahead or the bot log lines (findings 1 and 2). run-pass prints no such message (every `lock` call passes `check=False`, `run-pass.py:236-242`), so it has no case to assert. Readers: none found by my grep either. |
| 84 | drive-loop full loop against `lock.py` with no `lock.sh` | pass | `test_drive_loop.py`: `RELEASE_STUB`, `LOCK_PY`, and `LOCK_SH` stand-ins. Diff keeps every assertion. |
| 85 | only `lock.py` in the plugin root, the dependent tests pass | pass | `lock.sh` is deleted. The implementer reports 129/129 modules passing at the tip. Copy lists name `lock.py` and `plugin.py`. |
| 86 | left-alone tests unchanged | pass | `test_python_allow_rules_migration.py`, `test_fixture.py`, `test_task_clones_migration.py`, and the `test_discord.py:485` resolver case are absent from the diff or unchanged. |
| 87 | py_compile; docstring is the old header with the name changed; suites pass | pass | py_compile is in lint. The docstring is identical to `lock.sh` lines 2-59 with `# ` stripped and `lock.sh` changed to `lock.py` (I diffed them: no difference). The implementer reports the suite results. |
| 88 | report lists edited tests and readers | pass | Report 7 "Pre-existing tests edited" plus report 12's three. Readers: none. |
| 89 | no invariant regressions | pass | See below. |

## Invariants touched

- Rules agree across agents: holds. Every prompt now calls `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lock.py"`, and no agent, command, pipeline, or reference names `lock.sh`.
- Plugin paths stay portable: holds. All new call lines use `${CLAUDE_PLUGIN_ROOT}`.
- Merging stays gated: holds. No gh call added.
- No owner answer is lost: holds. `bot/` changes are text only, and `LOCK_READ_TIMEOUT` is unchanged.
- State upgrades are never skipped: holds. Lock, lane, and yield file names and the JSON shape are unchanged, and `templates/` is untouched.

## Contract checks

- spec-checklist: Contracts, Scope, Naming, and the Engine-invariant items for `commands/`, `pipelines/`, `references/`, `bot/`, and `scripts/` all hold.
- CONTEXT.md Key surfaces still names `scripts/lock.sh`. That is On merge work (Re-spec 3), not a branch finding.
- Design M7 Ported script contract holds:
  - path `scripts/lock.py`;
  - docstring verbatim apart from the name;
  - messages name the `.py`;
  - callers go through `plugin.script_cmd`, including the `--wait` attempt and code-repo;
  - `#!/usr/bin/env python3`.
- Out of scope: no behavior change, `migrations/` untouched, `allow.py` untouched.
- No invented constant: `NOTE_EVERY_MS = 60000` is the `.sh`'s 60000.
- Pre-existing test edits, each covered by a ticket rule:
  - Scope item 3's general rule, plus Re-spec 2 for `test_allow.py:299` and `test_allow_coverage.py:239-242`.
  - `test_allow_coverage.py:205-206`: inputs only, under the general rule.
  - `test_drive_loop.py`: `FLOCK_STUB` -> `RELEASE_STUB`, setup only.
  - `test_drive_end*.py`: `broken_flock` -> `broken_mutex`, setup only.
  - `test_lock.py`: the signal row additions, under criterion 76.
- Mutation record: `mutation-items.sh check <task checkout> origin/main implementer-7.md implementer-12.md` exited 0 with no item lines. It printed only the skip of `models/lock.json`, whose criterion-74 breaks are listed separately. I read the claim rows for T:620, 643, 659, 675, 701 and `test_lock_model.py:228`. Each cites an assertion that checks its claim. Lines 445, 603, 641, and 647 are the assertions or helper calls named.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section does not apply.

## Non-blocking notes

- Both scripts share one quirk, kept as is because the ticket keeps the `.sh` quirks. In `lock.py`, a signal that arrives during a `--wait` attempt that then acquires exits 129/130/143 without printing `ACQUIRED`, and the lock stays taken (`lock.py:171-180`). The `.sh` does the same: bash defers the trap until `$(...)` returns.
- `strict_realpath` (`lock.py:111-117`) may differ from coreutils `realpath -E` for a last component that is a symlink into a missing directory. Production passes real project dirs, so I did not chase it.
- `run-pass.py:170` adds `"lock"` to `PORTED`. This has no visible effect, since every `lock` call passes `check=False`. The implementer already reported it as out of scope.
- `test_allow.py:299` now samples `checkout.sh`. The `checkout` port will need the same switch (implementer's out-of-scope note).
- `MixedMutexTest.assert_waits_for` tells a waiting `lock.py` from a finished one with a 2-second window. Under the correct implementation the outcome does not depend on timing. Under the `lockf` break, a host that takes more than 2 s to start Python would let it pass. That is acceptable for a negative check, but it is a timing dependence.

## Coverage

- Read in full:
  - `scripts/lock.py` against the archived `lock.sh`;
  - `models/lock.json`, `test_lock_model.py`;
  - the `test_lock.py` diff and the wait and mutex helpers;
  - every caller and prompt diff (`bot/run.py`, `bot/board.py`, `commands/manage.md`, `managers.md`, `upgrade.md`, `pipelines/milestone.md`, `references/manage/merge.md`, `hooks/register.ts`, `scripts/agent-phase.sh`, `control.py`, `design-ahead.py`, `drive-end.py`, `drive-loop.sh`, `run-pass.py`, `upgrade-plan.sh`);
  - the test diffs of `test_drive_loop`, `test_drive_end`, `test_drive_end_sweep`, `test_upgrade_plan`, `test_run_pass`, `test_control`, `test_design_ahead*`, `test_agent_phase`, `test_take_request`, `test_allow`, `test_allow_coverage`, and `bot/tests/test_discord.py`.
- `git grep lock.sh` remainders, all allowed:
  - `bot/run.py` function `lock_sh` (the resolver, kept by the ticket);
  - the `test_discord.py:485` resolver case;
  - `models/lock.json` `origin.path`;
  - `test_drive_end.py` parameter `lock_sh` (shell text);
  - `test_drive_loop.py` `LOCK_SH` stand-in;
  - `test_fixture.py` `BASE_COMMIT`;
  - `test_lock.py` old-script cases;
  - `test_lock_model.py:229`;
  - migration-data tests.
- Runs:
  - `commands.lint` in full: rc 0;
  - `mutation-items.sh check`: exit 0;
  - an edge-input probe of the archived `lock.sh` against `lock.py` (24 cases, exit and stdout equal).
- Conventions: `lock.py`'s `sys.path` and `plugin` import and `main(argv)` shape match `scripts/control.py:43-47,318-343` and `scripts/code-repo.py:14-30`.
- Review checklist: Every diff, Scripts, Bot, Hook, and Engine prompts all applied, with no further findings.
- Not run, by rule: acceptance, e2e, and bot tests (bot tests also skip locally without discord.py).
- UI inspection: not run. `commands.preview` is empty and the diff has no browser UI.

## Required fixes

- [ ] scripts/design-ahead.py:194 - Add an `AdoptTest` case in `tests/acceptance/test_design_ahead.py`. It records `M2` (`self.ok("record", "M2", "1 design")`), then runs `adopt M2` with `XDG_STATE_HOME` under a regular file (as `test_control.py:195-199` does). Assert exit 1 and stderr containing `lock.py status failed`. Record its mutation: `design-ahead.py:194` `"lock.py status failed: %s"` -> `"lock.sh status failed: %s"` must fail that assertion (stderr goes from `lock.py status failed: ...` to `lock.sh status failed: ...`).
- [ ] bot/run.py:218 - In `bot/tests/test_discord.py:1083` (`test_a_failed_lock_read_does_not_hold_the_request_back`), bind `self.assertLogs("code-factory-bot", "WARNING") as logs`. Assert that a `logs.output` entry contains `lock.py status failed for ` in the three status rows, and `lock.py yield-requested failed for ` in the `yield-requested exits 2` row. Record its mutations: `bot/run.py:218` `"lock.py status failed for"` -> `"lock.sh status failed for"` fails the status rows, and `bot/run.py:226` `"lock.py yield-requested failed for"` -> `"lock.sh yield-requested failed for"` fails the yield row (run where discord.py is installed).

## Verdict
verdict: REQUEST_CHANGES
tip: 9ba79e6f0cc2d4b37f1582861b3dde77eafcbb10
text-only: no
