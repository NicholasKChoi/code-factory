# ENG-282 implementer report 5 (Rework 1)

- Ticket: ENG-282 (`$PROJECT_DIR/tickets/ENG-282-checkout-model.md`), Rework 1 from reports/ENG-282-review-4.md
- Branch: `eng-282-checkout-model`
- Tip: `66c32bc2385dd732bd5d0702b6eada835f9f5174` (one commit on top of the bounced tip 734544609ba3d425304bae59fc8961240845e3c7)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-282-checkout-model`

`checkout.sh task` reused the checkout at 734544609ba3 (no move). The checkout holds no `origin/eng-282-checkout-model` ref, so the own-commit check was skipped per common.md Checkouts.

## Required fixes applied

- [x] `tests/acceptance/test_checkout_model.py` `state_legacy`: the bare `git worktree add -b` call replaced verbatim by `self.s.legacy_worktree(BRANCH, f"origin/{BRANCH}")`. `Scratch.legacy_worktree` builds the same path (`<factory>/worktrees/eng-1`, `fixture.py:149`) with the same `worktree add -q -b <branch> <path> <base>` call.
- [x] `World.tip()` deleted; `make_clone` now takes `path` only, its `tag`/`project` parameters and both `if` blocks gone (its one caller, `state_untagged`, passed neither).
- [x] Module docstring lines 3-5 replaced with the exact text given.

Ticket boxes ticked.

## Files touched

- `tests/acceptance/test_checkout_model.py`: the three fixes above (+3 / -10).

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_checkout_model.py`: 270 tests, OK (86 s). Encodes: the checkout model loads (totality, reachability, exits), every transition passes on the live `checkout.sh`, no gh call and origin refs unchanged per test (`assert_untouched` cleanup), inputs cover every subcommand and a usage error, every exit 0-5 produced, no pattern pins an interpreter or extension.
- `test_ci_shard.py`: 8 tests, OK.
- `commands.unit` (`bot/tests`): 163 tests, OK (66 skipped: discord.py absent locally, as REPO.md notes).
- Acceptance spec run: the single-file command above (`commands.acceptanceSetup` is empty), result OK.

No pre-existing test edited.

## Doc claims

- Docstring: "plus the few bystanders the cases need (a `debug/eng-1` task checkout, a stale worktree admin dir, another project's unreadable TASK-GRAPH.md)". True by `World.state_debug_task` (builds `debug/eng-1`), `World.state_stale_admin` (worktree dir removed, admin dir left), `World.state_task_bad_graph` (writes `projects/broken/TASK-GRAPH.md` holding no table). Text is the review's verbatim replacement.

## Pinned outputs

None.

## Mutation checks

`mutation-items.sh` line: `at 66c32bc2385dd732bd5d0702b6eada835f9f5174 94e908b5a8a22712`

The checks ran in the scratch `mutate-ENG-282`, created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-282 eng-282-checkout-model eng-282-checkout-model` at tip 66c32bc. The task checkout was clean and committed, so nothing was copied in and no scratch commit was needed. No provisioning was run (stdlib-only tests, `commands.codegen` unset). Each break was applied by `/tmp/implementer-ENG-282/mutate.py` (exact-text replacement in the scratch), the named test run from `tests/acceptance` with `python3 -m unittest`, then `git checkout -- <file>` and `git diff --exit-code`. `tree-record.sh` on the task checkout before the scratch: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after removing the scratch: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. They match.

### Test-file items and claims

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_checkout_model.py:554 | every `self.args("task",` in the test file replaced by `self.args("zz",` | tests/acceptance/test_checkout_model.py:557 |
| tests/acceptance/test_checkout_model.py:557 | same break, then the same for `scratch`, `fetch`, `remove`, `clean`, `convert` (six breaks, each failing) | tests/acceptance/test_checkout_model.py:557 |
| claim tests/acceptance/test_checkout_model.py:554 covers `task` | `self.args("task",` replaced by `self.args("zz",` | tests/acceptance/test_checkout_model.py:557 |
| claim tests/acceptance/test_checkout_model.py:554 covers `scratch` | `self.args("scratch",` replaced by `self.args("zz",` | tests/acceptance/test_checkout_model.py:557 |
| claim tests/acceptance/test_checkout_model.py:554 covers `fetch` | `self.args("fetch",` replaced by `self.args("zz",` | tests/acceptance/test_checkout_model.py:557 |
| claim tests/acceptance/test_checkout_model.py:554 covers `remove` | `self.args("remove",` replaced by `self.args("zz",` | tests/acceptance/test_checkout_model.py:557 |
| claim tests/acceptance/test_checkout_model.py:554 covers `clean` | `self.args("clean",` replaced by `self.args("zz",` | tests/acceptance/test_checkout_model.py:557 |
| claim tests/acceptance/test_checkout_model.py:554 covers `convert` | `self.args("convert",` replaced by `self.args("zz",` | tests/acceptance/test_checkout_model.py:557 |
| claim tests/acceptance/test_checkout_model.py:554 has a usage-error input | `input_no_args` returns `self.args("task")` instead of `self.args()` | tests/acceptance/test_checkout_model.py:558 |
| tests/acceptance/test_checkout_model.py:558 | same `input_no_args` break | tests/acceptance/test_checkout_model.py:558 |
| tests/acceptance/test_checkout_model.py:560 | model JSON: exit 0 dropped from `exits`, its transitions moved to exit 5 | tests/acceptance/test_checkout_model.py:561 |
| tests/acceptance/test_checkout_model.py:561 | same break (exit 0); exits 1 to 5 dropped in turn fail the same line | tests/acceptance/test_checkout_model.py:561 |
| claim tests/acceptance/test_checkout_model.py:560 exit 0 | exit 0 dropped, its transitions to 5 | tests/acceptance/test_checkout_model.py:561 |
| claim tests/acceptance/test_checkout_model.py:560 exit 1 | exit 1 dropped, its transitions to 5 | tests/acceptance/test_checkout_model.py:561 |
| claim tests/acceptance/test_checkout_model.py:560 exit 2 | exit 2 dropped, its transitions to 5 | tests/acceptance/test_checkout_model.py:561 |
| claim tests/acceptance/test_checkout_model.py:560 exit 3 | exit 3 dropped, its transitions to 5 | tests/acceptance/test_checkout_model.py:561 |
| claim tests/acceptance/test_checkout_model.py:560 exit 4 | exit 4 dropped, its transitions to 5 | tests/acceptance/test_checkout_model.py:561 |
| claim tests/acceptance/test_checkout_model.py:560 exit 5 | exit 5 dropped, its transitions to 4 | tests/acceptance/test_checkout_model.py:561 |
| tests/acceptance/test_checkout_model.py:563 | model pattern `^{script}: no base origin/nope$` gets ` bash` appended | tests/acceptance/test_checkout_model.py:567 |
| tests/acceptance/test_checkout_model.py:565 | every `{script}` in the model JSON replaced by `SCRIPT` | tests/acceptance/test_checkout_model.py:565 |
| tests/acceptance/test_checkout_model.py:567 | same pattern with ` bash` appended | tests/acceptance/test_checkout_model.py:567 |
| claim tests/acceptance/test_checkout_model.py:563 no `bash` | ` bash` appended to that pattern | tests/acceptance/test_checkout_model.py:567 |
| claim tests/acceptance/test_checkout_model.py:563 no `sh` | ` sh` appended | tests/acceptance/test_checkout_model.py:567 |
| claim tests/acceptance/test_checkout_model.py:563 no `python` | ` python` appended | tests/acceptance/test_checkout_model.py:567 |
| claim tests/acceptance/test_checkout_model.py:563 no `python3` | ` python3` appended | tests/acceptance/test_checkout_model.py:567 |
| claim tests/acceptance/test_checkout_model.py:563 no `.sh` extension | `\\.sh` appended | tests/acceptance/test_checkout_model.py:567 |
| claim tests/acceptance/test_checkout_model.py:563 no `.py` extension | `\\.py` appended | tests/acceptance/test_checkout_model.py:567 |
| claim tests/acceptance/test_checkout_model.py:563 patterns name the script by `{script}` (rejected alternative: the literal name) | pattern written `^checkout\\.sh: no base origin/nope$` | tests/acceptance/test_checkout_model.py:567 |

### Production breaks re-run for the changed `state_legacy` builder

Each break in the scratch's `scripts/checkout.sh` (same breaks as report 3); the model test named failed on its own check in `modelcheck.py` `_run_transition`.

| break | test that failed and why |
|-------|--------------------------|
| `clean` removes a legacy worktree | `test_sh_legacy_on_clean`: `removed ...` does not match `^kept \S+/worktrees/eng-1 \(legacy worktree\)$` |
| `scratch` replaces a legacy worktree | `test_sh_legacy_on_scratch`: exit 0, expected 5 |
| `remove` of a legacy worktree goes on | `test_sh_legacy_on_remove`: exit 0, expected 5 |
| `task` at a legacy path goes on | `test_sh_legacy_on_task`: exit 1 (`lost a race`), expected 5 |
| `convert` converts nothing | `test_sh_legacy_on_convert`: expected 1 stdout line, got 0 |
| `convert` ignores the mount point | `test_sh_legacy_on_convert_mounted`: exit 0, expected 3 |

The rest of report 3's production-break table covers builders this rework did not change.

## Codegen, build, lint

- codegen, build: not set in REPO.md.
- `commands.lint` (bash -n, py_compile, shellcheck, allow-coverage 19 OK, load-budget 8 OK, migration-check): exit 0.
- `git diff --stat origin/main`: only `tests/acceptance/models/checkout.json` and `tests/acceptance/test_checkout_model.py`; nothing a tool changed on its own.

## Invariant check

- Merging stays gated: upheld. The model runs only `checkout.sh`, and the fake `gh` fails any test whose script calls it.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds or changes

None beyond the review's checklist.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 66c32bc2385dd732bd5d0702b6eada835f9f5174
