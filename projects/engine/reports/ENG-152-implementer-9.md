# ENG-152 implementer (9): Rework 2

- Ticket: ENG-152 (Rework 2, review bounce from `ENG-152-review-8.md`)
- Branch: `eng-152-run-pass-fast-path`, tip `b4db9681de6c5cb9c7ffdf5b5637e8c7be4c0736` (one commit on top of `d904e35`)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-152-run-pass-fast-path`
- Checkout call: `checkout.sh task ... eng-152-run-pass-fast-path origin/main` printed `reused ... d904e35`. The checkout holds no `origin/eng-152-run-pass-fast-path` ref, so the own-commit check is skipped (common.md Checkouts, Skips), and the tip did not move.
- Status: **needs_review**

## Required fixes (all three ticked in the ticket)

1. Finding 1: recorded a break for each of the two unbacked items (see Mutation checks, breaks 1 and 2). Both fail on their own item.
2. Finding 2: applied verbatim. `scripts/run-pass.py:1302` `_impl_inputs` now returns `[f"Rework: the latest Rework heading is {x['rework']}."]`. `:901` now uses the placeholder `"none (a re-spec of started work)"`. No test asserted either string (grep of `tests/acceptance/test_run_pass.py`), so no test changed.
3. Finding 3: `LockTest.setUp` calls `super().setUp()`, `self.row(status="draft")`, and `self.reply("spec-gate", READY)`. The two lines are removed from `test_lock_held`, `test_push`, `test_no_push`, and `test_failed_push`. The `row` line is removed from `test_lock_renewed_and_released`, which keeps its own `reply` override.

## Files touched

- `scripts/run-pass.py`: the implementer rework input line and its no-Rework placeholder.
- `tests/acceptance/test_run_pass.py`: `LockTest.setUp` added, and the repeated setup removed from five tests.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_run_pass.py`: 66 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK (36 skipped because discord.py is not installed, as REPO.md Tooling gaps says).
- I did not run the full acceptance suite. That run belongs to acceptance-test.
- No acceptance spec file was added. `test_run_pass.py` is this ticket's acceptance-harness file (criterion 26). This pass edited only `LockTest`, and its five tests pass.

## Pre-existing tests edited

- `test_run_pass.py:LockTest.test_lock_held`, `test_push`, `test_no_push`, `test_failed_push`: the `row`/`reply` setup moved to `setUp`. Allowed by Rework 2 Required fix 3.
- `test_run_pass.py:LockTest.test_lock_renewed_and_released`: the `row` setup moved to `setUp`. Allowed by Required fix 3. No assertion changed.

## Doc claims

- `"Rework: the latest Rework heading is {heading}."` is true by construction: at `run-pass.py:899-901`, `extra["rework"]` is `latest_rework(text)["heading"]`.
- `"none (a re-spec of started work)"`: this is used only when `latest_rework` finds no `## Rework` heading on a `rework` row. Stage 1 sets a row to `rework` only when the row has a `branch` and is re-specced (`spec_pass`).

## Mutation checks

All breaks ran in the `mutate-ENG-152` scratch (`checkout.sh scratch ... mutate-ENG-152 eng-152-run-pass-fast-path eng-152-run-pass-fast-path`, at `b4db968`). The task checkout was clean and committed, so nothing was copied in. Provisioning: none. The script is stdlib only, and `codegen` and `acceptanceSetup` are empty. I used one break at a time with the driver `/tmp/eng152-mut/mut.py`. Each break was reset with `git checkout -- scripts/run-pass.py` and confirmed by `git diff --exit-code` printing `reset clean` every time.

| # | Break (`scripts/run-pass.py`) | Item checked | Failure on its own check | Reset |
|---|---|---|---|---|
| 1 | `choose_model` :273: inserted `elif agent == "acceptance-test": model = "opus"` before `else` | `ModelTableTest.test_table` row `(("acceptance-test", "high"), {}, ("sonnet", False))` | subTest `args=('acceptance-test', 'high')`: `('opus', False) != ('sonnet', False)`. The spec-gate row still passes. | yes |
| 2 | `finish` :775: the condition becomes `... and self.limit_hit is None and not why.startswith("unparsed")`. This is the rejected alternative: rerun only on a missing report. | `LaunchTest.test_rerun_missing_and_unparsed`, the unparsed case ENG-2 | :819 `assertEqual(len(reports), 2)`: `1 != 2`. ENG-1 (missing report) still reruns under this break, so the failing loop pass is ENG-2. | yes |
| 3 | `take_lock` :1170: `raise LockHeld(held)` -> `pass` | `LockTest.test_lock_held` (setup moved) | :941 `assertEqual(p.returncode, 1)`: `10 != 1` | yes |
| 4 | `release_lock` :1187: `lock.sh release` -> `pass` | `LockTest.test_lock_renewed_and_released` (setup moved), release assertion | :952 `lock.sh status` is not empty (the driver's lock is still there) | yes |
| 5 | `take_lock` renew loop: `lock.sh renew` -> `pass` | `LockTest.test_lock_renewed_and_released`, renew assertion | :951 `'acceptance-session' not found in ''` | yes |
| 6 | `commit` :1145: `if self.cfg.get("pushState")` -> `if False` | `LockTest.test_push` (setup moved) | :958 `[] != ['<sha>']` | yes |
| 7 | `commit` :1145: -> `if True` | `LockTest.test_no_push` (setup moved) | :962 `ls-remote` shows `refs/heads/code-factory-state` | yes |
| 8 | `commit` :1148: the push failure is logged as `push exit <n>` and not `issue: state push failed` | `LockTest.test_failed_push` (setup moved) | :970 `'issue: state push failed' not found in` the run log | yes |

- `tree-record.sh` on the task checkout before creating the scratch: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, with an empty status listing.
- After `checkout.sh remove ... mutate-ENG-152` (which printed `removed`): `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, with an empty status listing. The two records match.
- Unmatched items: none. Rework 2 changed no assertion in the LockTest tests. Breaks 3-8 show that each of those tests still fails for a real reason with the shared setup.

## Codegen, build, lint

- `codegen` and `build`: not set.
- `commands.lint` through run.sh: exit 0. It covers `bash -n`, `py_compile` of `scripts/*.py` and `tests/acceptance/*.py`, and shellcheck.
- `git diff --stat d904e35`: only the two files above. No tool-made changes.

## Invariant check

- Rules agree across agents: holds now. The implementer prompt passes the latest Rework heading as an input only. It no longer contradicts `agents/implementer.md` Load the task after a Re-spec of started work.
- Merging stays gated, No owner answer is lost, and Plugin paths stay portable: not affected by this pass.

## Unverified assumptions added

None.

## Out-of-scope findings

None new. Review-8's non-blocking notes still stand: the usage-limit match on successful sessions, plan accuracy, and stack drift onto `eng-151-verdict-py` `2e836a0`.
