# ENG-282 implementer report (3)

- Ticket: ENG-282, branch `eng-282-checkout-model`, tip `734544609ba3d425304bae59fc8961240845e3c7` (one commit on `origin/main` fc5887baba5501cef53bc7718b697fa4dbef3c71, which is `origin.commit`).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-282-checkout-model` (created fresh by `checkout.sh task`; no pre-call record needed).

## Files touched

- `tests/acceptance/models/checkout.json` (new): total model of `checkout.sh`. 26 states (worlds around `<root>/eng-1`), 17 inputs, 267 transitions, no `impossible` entries (every pair is a real transition, so every pair runs on the live `.sh`). `initial` lists every state, since each builder makes its world from a fresh scratch. Written by a throwaway generator that recorded the live script's exit, stdout, stderr, and resulting state for each pair; I reviewed the recorded results against the script header (the generator is not in the repo).
- `tests/acceptance/test_checkout_model.py` (new): `World` mixin (builders `state_*`, predicates `is_*`, argv `input_*`), `CheckoutModel(World, ModelCase)` with `MODEL = "checkout"`, and `ModelFileTest` with the three file-level tests. It imports only `ModelCase`/`load_model` from `modelcheck` and `PLUGIN_ROOT`, `TIMEOUT`, `Scratch` from `fixture`; it does not import `test_checkout` or `CheckoutCase`, so `test_checkout.py`'s tests run once. Helpers were copied (push of origin `eng-1`, origin clone/advance/rewrite, the gh logger, the origin-refs check), not imported.
- No change to `scripts/checkout.sh`, `test_checkout.py`, `modelcheck.py`, or `fixture.py`.

## Design notes

- States: absent target (`empty`, `debug-task`, `stale-admin`); task checkouts by graph row (`task-clean`, `-live`, `-retired`, `-archived`, `-bad-graph`) and by relation to origin (`task-behind`, `-rewritten`, `-replay`, `-conflict`, `-stuck`, `-dirty`, `-untracked`); `legacy`, `legacy-detached`, `legacy-differs`, `legacy-operation`; `untagged`, `scratch-own`, `scratch-other`, `plain`, `plain-holding`, `file`, `link`.
- Inputs: `task`, `task-bad-base`, `task-self-base`, `task-bad-timeout`, `scratch`, `scratch-bad-ref`, `fetch`, `fetch-missing`, `remove`, `remove-nested`, `clean`, `convert`, `convert-mounted`, `no-args`, `bad-count`, `bad-slug`, `no-repo-md`. Inputs whose result is the same in all 26 states are one `*` transition.
- Quirks of the shell recorded as they are: a `task` call that fails after `fetch_origin` (`task-bad-base`, or exit 4 on `task-conflict`) fetches the origin move, so a `task-rewritten`, `task-replay`, or `task-conflict` world becomes `task-stuck`; `fetch` has the same effect. The header documents this ("origin moved in an earlier call that fetched the move and stopped before reconciling").
- Builders make task and scratch checkouts with `_sh_path()` (the live `.sh`, else the copy at `origin.commit`), so they do not depend on the impl under test. Rows are added with `Scratch.add_row` and `graph.sh archive` (live `graph.sh`).
- gh and origin guard: the world writes a gh that logs calls and exits 1; a cleanup registered per scratch fails the test when the log is non-empty, when origin's refs differ from what the builder left, or when a `.tmp-*` dir is left under the root.
- `task-conflict` installs a `git` wrapper that drops the output of `rebase` calls: git's conflict report (hints, advice) differs between git versions (`advice.*` config did not silence it on 2.43), and the model pins the script's own `replaying ... conflicted or failed` line.
- Patterns: stderr prefix and script names are `{script}`; the exit-5 and `convert` rerun text is `\S+ '\S*{script}' convert '\S+'`, so it matches `bash '<self>'` and `python3 '<self>'`. The usage line is pinned by prefix, and the guard stop by its first clause.
- Interpreter word (spec-gate note): `\b(bash|sh|python3?)\b` or `\.(sh|py)\b`, in `INTERPRETER_OR_EXTENSION`.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_checkout_model.py`: 270 run (267 transitions' `sh` tests, 3 file tests), OK, 85 s. Invariants: every (state, input) pair behaves as the model says on the live `.sh`; states are disjoint after each run; no gh call; origin refs unchanged; no tmp dir left.
- `commands.lint` run through `run.sh`: py_compile of `bot`, `scripts`, `tests/acceptance`; `bash -n`; `shellcheck -S warning` (present); `test_allow_coverage.py` (19 OK); `test_load_budget.py` (8 OK); `migration-check.sh`: all exited 0.
- `test_ci_shard.py`: 8 OK. `commands.unit` (`bot/tests`): 163 run, OK (skipped=66, discord.py absent locally, as `REPO.md` says).
- Acceptance spec files added: `tests/acceptance/test_checkout_model.py`, single-file command `python3 -m unittest discover -s tests/acceptance -p test_checkout_model.py` (`commands.acceptanceSetup` is empty), result above.
- Not run: the whole `commands.acceptance` suite (acceptance-test's), `test_checkout.py` (unchanged).

## Pre-existing tests edited

None.

## Doc claims

- `test_checkout_model.py` docstring: "Every state is a world around the path `<root>/eng-1` ... plus the few bystanders the cases need (a `debug/eng-1` task checkout, a stale worktree admin dir)": `state_debug_task`, `state_stale_admin`. "Builders create task and scratch checkouts with the shell original from `_sh_path()`": `World.build`, used by `make_task`, `state_scratch_own`, `state_debug_task`, `state_plain_holding`.
- `World.silence_rebase` docstring: "git's conflict report (hints, advice) differs between git versions, so a git wrapper drops it": the wrapper in that method; I saw the hints stay under both `advice.*` keys on git 2.43.
- `assert_untouched` docstring: "No gh call, origin's refs as the builder left them, and no `.tmp-*` dir left under the root": the three checks in that function.
- `World.probe` docstring: "With `alternates` the checkout can read origin's objects ...": `GIT_ALTERNATE_OBJECT_DIRECTORIES` in `probe`.

## Pinned outputs

Every transition's exit and lines are what the live `checkout.sh` printed when the model was recorded (for example `task-clean-on-task`: `reused <path> <sha>`; `task-stuck-on-task`: exit 4 guard stop; `legacy-on-convert-mounted`: exit 3 and the two `normal-shell:` lines). Test name per transition: `CheckoutModel.test_sh_<state>_on_<input>` with `-` as `_`.

## Mutation checks

`mutation-items.sh` line: `at 734544609ba3d425304bae59fc8961240845e3c7 5dd13c2612d8b0ca`

The checks ran in the scratch `mutate-ENG-282`, made with `checkout.sh scratch ... mutate-ENG-282 eng-282-checkout-model eng-282-checkout-model`. The two new files were copied in and committed there. No provisioning was needed (stdlib only, no codegen). Each break was applied by `/tmp/implementer-ENG-282/mutate.py` (exact-text replacement), the named tests run from `tests/acceptance` with `python3 -m unittest`, then `git checkout -- <file>` and `git diff --exit-code`. `tree-record.sh` of the task checkout: taken before the final two edits to the test file (assertion removed, docstring), `?? tests/acceptance/models/checkout.json`, `?? tests/acceptance/test_checkout_model.py`, hash `7f9dd27602bdc639e4009573d77640bca32a0912`; taken again after the scratch was removed: same listing, hash `496c1108a38b0ab661905259414a4299546c1b62`. The hashes differ because of those two edits, which were made before the scratch was synced; the breaks only ever wrote inside the scratch path, never the task checkout, and the later commit shows the same two files.

### Test-file items and claims

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_checkout_model.py:561 | `input_*` for `task` made to run `zz` (all four task inputs) | tests/acceptance/test_checkout_model.py:564 |
| tests/acceptance/test_checkout_model.py:564 | same break, and the same for `scratch`, `fetch`, `remove`, `clean`, `convert` (six breaks) | tests/acceptance/test_checkout_model.py:564 |
| claim tests/acceptance/test_checkout_model.py:561 covers `task` | `self.args("task",` replaced by `self.args("zz",` in the test file | tests/acceptance/test_checkout_model.py:564 |
| claim tests/acceptance/test_checkout_model.py:561 covers `scratch` | `self.args("scratch",` replaced by `"zz"` | tests/acceptance/test_checkout_model.py:564 |
| claim tests/acceptance/test_checkout_model.py:561 covers `fetch` | `self.args("fetch",` replaced by `"zz"` (inputs `fetch`, `fetch-missing`) | tests/acceptance/test_checkout_model.py:564 |
| claim tests/acceptance/test_checkout_model.py:561 covers `remove` | `self.args("remove",` replaced by `"zz"` (five inputs) | tests/acceptance/test_checkout_model.py:564 |
| claim tests/acceptance/test_checkout_model.py:561 covers `clean` | `self.args("clean",` replaced by `"zz"` | tests/acceptance/test_checkout_model.py:564 |
| claim tests/acceptance/test_checkout_model.py:561 covers `convert` | `self.args("convert",` replaced by `"zz"` (inputs `convert`, `convert-mounted`) | tests/acceptance/test_checkout_model.py:564 |
| claim tests/acceptance/test_checkout_model.py:561 has a usage-error input | `input_no_args` returns `self.args("task")` instead of `self.args()` | tests/acceptance/test_checkout_model.py:565 |
| tests/acceptance/test_checkout_model.py:565 | same `input_no_args` break | tests/acceptance/test_checkout_model.py:565 |
| tests/acceptance/test_checkout_model.py:567 | model JSON: exit 0 dropped from `exits`, its transitions moved to exit 5 | tests/acceptance/test_checkout_model.py:568 |
| tests/acceptance/test_checkout_model.py:568 | same break (exit 0); exits 1 to 5 in turn give the same failure | tests/acceptance/test_checkout_model.py:568 |
| claim tests/acceptance/test_checkout_model.py:567 exit 0 | exit 0 dropped, transitions to 5 | tests/acceptance/test_checkout_model.py:568 |
| claim tests/acceptance/test_checkout_model.py:567 exit 1 | exit 1 dropped, transitions to 5 | tests/acceptance/test_checkout_model.py:568 |
| claim tests/acceptance/test_checkout_model.py:567 exit 2 | exit 2 dropped, transitions to 5 | tests/acceptance/test_checkout_model.py:568 |
| claim tests/acceptance/test_checkout_model.py:567 exit 3 | exit 3 dropped, transitions to 5 | tests/acceptance/test_checkout_model.py:568 |
| claim tests/acceptance/test_checkout_model.py:567 exit 4 | exit 4 dropped, transitions to 5 | tests/acceptance/test_checkout_model.py:568 |
| claim tests/acceptance/test_checkout_model.py:567 exit 5 | exit 5 dropped, transitions to 4 | tests/acceptance/test_checkout_model.py:568 |
| tests/acceptance/test_checkout_model.py:570 | pattern `^{script}: no base origin/nope$` gets ` bash` appended | tests/acceptance/test_checkout_model.py:574 |
| tests/acceptance/test_checkout_model.py:572 | every `{script}` in the JSON replaced by `SCRIPT` | tests/acceptance/test_checkout_model.py:572 |
| tests/acceptance/test_checkout_model.py:574 | same pattern with ` bash` appended | tests/acceptance/test_checkout_model.py:574 |
| claim tests/acceptance/test_checkout_model.py:570 no `bash` | ` bash` appended to that pattern | tests/acceptance/test_checkout_model.py:574 |
| claim tests/acceptance/test_checkout_model.py:570 no `sh` | ` sh` appended | tests/acceptance/test_checkout_model.py:574 |
| claim tests/acceptance/test_checkout_model.py:570 no `python` | ` python` appended | tests/acceptance/test_checkout_model.py:574 |
| claim tests/acceptance/test_checkout_model.py:570 no `python3` | ` python3` appended | tests/acceptance/test_checkout_model.py:574 |
| claim tests/acceptance/test_checkout_model.py:570 no `.sh` extension | `\\.sh` appended | tests/acceptance/test_checkout_model.py:574 |
| claim tests/acceptance/test_checkout_model.py:570 no `.py` extension | `\\.py` appended | tests/acceptance/test_checkout_model.py:574 |
| claim tests/acceptance/test_checkout_model.py:570 patterns name the script by `{script}` (rejected alternative: the literal name) | pattern written `^checkout\\.sh: no base origin/nope$` | tests/acceptance/test_checkout_model.py:574 |

I removed the assertion `self.assertEqual(self.model.exits, (0, 1, 2, 3, 4, 5))` from the exit test: `load_model` already requires `exits` to equal the set of transition exits, so no break could fail it independently.

### Production breaks against the model tests (ticket criterion 3 and the Scope cases)

Each break is in the scratch's `scripts/checkout.sh`; the model tests named ran and failed on their own check (the stdout/stderr pattern, the exit code, or the state predicate, as shown). The failing assertion is in `modelcheck.py` `_run_transition` except the last two, which fail in the cleanup `assert_untouched` (`tests/acceptance/test_checkout_model.py:31`, `:34`).

| break | test that failed and why |
|-------|--------------------------|
| `clean` removes a task on a live row | `task_live_on_clean`: `removed` does not match `^kept ... (live row)$` |
| `clean` removes under `debug/` | `debug_task_on_clean`: `removed` vs `kept ... (debug branch)` |
| `clean` removes a task on no row | `task_clean_on_clean`: `removed` vs `kept ... (no graph row)` |
| `clean` removes a legacy worktree | `legacy_on_clean`: `removed` vs `kept ... (legacy worktree)` |
| `clean` removes an untagged clone | `untagged_on_clean`: `removed` vs `kept ... (no checkout tag)` |
| `clean` removes another project's scratch | `scratch_other_on_clean`: stdout expected empty, got `removed` |
| `clean` keeps a retired-row task | `task_retired_on_clean`: `kept (live row)` vs `removed` |
| `clean` ignores archive rows (keeps an archived one) | `task_archived_on_clean`: `kept (no graph row)` vs `removed` |
| `clean` keeps this project's scratch | `scratch_own_on_clean`: line `kept` vs `removed` |
| `clean` goes on past an unreadable graph | `task_bad_graph_on_clean`: exit 0, expected 1 |
| `clean` drops the stale admin `cleanup:` line | `stale_admin_on_clean`: expected 1 stdout line, got 0 |
| `scratch` replaces a task checkout | `task_clean_on_scratch`, `task_live_on_scratch`: exit 0, expected 2 |
| `scratch` replaces an untagged clone | `untagged_on_scratch`: exit 0, expected 2 |
| `scratch` replaces another project's scratch | `scratch_other_on_scratch`: exit 0, expected 2 |
| `scratch` replaces a plain dir holding a checkout | `plain_holding_on_scratch`: exit 0, expected 2 |
| `scratch` replaces a file and a symlink | `file_on_scratch`, `link_on_scratch`: exit 0, expected 2 |
| `scratch` replaces a legacy worktree | `legacy_on_scratch`: exit 0, expected 5 |
| `scratch` keeps an existing own scratch | `scratch_own_on_scratch`: exit 1 (lost a race), expected 0 |
| `scratch` unknown ref exits 1 | `scratch_bad_ref`: exit 1, expected 3 |
| `remove` deletes an untagged clone | `untagged_on_remove`: exit 0, expected 2 |
| `remove` acts on a file and a symlink | `file_on_remove`, `link_on_remove`: exit 0, expected 2 |
| `remove` deletes a plain dir holding a checkout | `plain_holding_on_remove`: exit 0, expected 2 |
| `remove` acts on a path inside a checkout | `task_clean_on_remove_nested`, `untagged_on_remove_nested`: exit 0, expected 2 |
| `remove` of a legacy worktree goes on | `legacy_on_remove`: exit 0, expected 5 |
| `remove` leaves emptied parents | `plain_holding_on_remove_nested`: `is_empty` false, `plain` true |
| `remove` deletes nothing | `plain_on_remove`, `task_clean_on_remove`: `is_empty` false after the input |
| `remove` of an absent path prints another word | `empty_on_remove`: `gone` vs `^absent` |
| `task` does not fast-forward | `task_behind_on_task`: `reused` vs `updated` |
| `task` does not reset a rewritten origin | `task_rewritten_on_task`: `reused` vs `updated` |
| replay guard off | `task_stuck_on_task`: exit 0, expected 4 |
| rebase skipped | `task_replay_on_task` (`reused` vs `updated`), `task_conflict_on_task` (exit 0, expected 4) |
| conflicting replay not aborted | `task_conflict_on_task`: `is_task_stuck` false after the input |
| dirty tree moved over | `task_dirty_on_task`: exit 0, expected 4 |
| untracked file overwritten | `task_untracked_on_task`: exit 1, expected 4 |
| `task` at a legacy path goes on | `legacy_on_task`: exit 1, expected 5 |
| `task` at a plain dir goes on | `plain_on_task`, `plain_holding_on_task`: `lost a race` vs `not a checkout` |
| `task` at a scratch goes on | `scratch_own_on_task`, `scratch_other_on_task`: `lost a race` vs `not a task checkout` |
| missing base exits 1 | `empty_on_task_bad_base`, `task_clean_on_task_bad_base`: exit 1, expected 3 |
| `<base>` equal to `<branch>` accepted | `task_self_base`: exit 0, expected 2 |
| bad `CODE_FACTORY_FETCH_TIMEOUT` exits 1 | `task_bad_timeout`: exit 1, expected 2 |
| `task` prints `made` for `created` | `empty_on_task`: `made` vs `^created` |
| `task` prints `updated` for `reused` | `task_clean_on_task`: `updated` vs `^reused` |
| `fetch` into a plain or untagged dir goes on | `plain_on_fetch` (exit 1, expected 2), `untagged_on_fetch` (exit 3, expected 2) |
| unresolvable `fetch` branch exits 1 | `task_clean_on_fetch_missing`: exit 1, expected 3 |
| `fetch` prints nothing | `task_clean_on_fetch`: expected 1 stdout line, got 0 |
| `convert` keeps a detached worktree | `legacy_detached_on_convert`: `is_empty` false, `legacy-detached` true |
| `convert` converts a worktree whose branch differs | `legacy_differs_on_convert`: expected 2 lines, got `converted` |
| `convert` ignores an operation in progress | `legacy_operation_on_convert`: expected 2 lines, got `removed` |
| `convert` converts nothing | `legacy_on_convert`: expected 1 line, got 0 |
| `convert` ignores the mount point | `legacy_on_convert_mounted`: exit 0, expected 3 |
| no arguments no longer exits 2 | `no_args`: exit 1, expected 2 |
| wrong argument count unchecked | `bad_count`: exit 1, expected 2 |
| bad slug accepted | `bad_slug`: exit 0, expected 2 |
| missing `REPO.md` exits 1 | `no_repo_md`: exit 1, expected 2 |
| `clean` calls `gh` | `task_clean_on_clean`: cleanup `assert_untouched`, "the script called gh: 'pr list\n'" (`test_checkout_model.py:31`) |
| `remove` pushes a ref to origin | `task_clean_on_remove`: cleanup `assert_untouched`, "origin refs changed" (`test_checkout_model.py:34`) |

## Codegen, build, lint

No `codegen` or `build` command is set. Lint results above; every stage ran.

## Invariant check

- Merging stays gated: the model only runs `checkout.sh`, and a gh stub that logs and fails makes any `gh` call fail the test; the mutation above shows it does.
- Rules agree across agents, state upgrades, bot, plugin paths: untouched (no prompt, template, migration, or bot file changes).

## Unverified assumptions added

None. Test-only; every behavior is the live script's, run for real.

## Defects fixed

None (no production code touched).

## Out-of-scope findings

None found in code the diff does not touch. One behavior to carry into the port as is (the model pins it): a `task` call that fetches an origin move and then stops (exit 3 on an unresolved base, exit 4 on a conflict) leaves the checkout as `task-stuck`, so the next `task` stops at the replay guard.

## Verdict
verdict: needs_review
tip: 734544609ba3d425304bae59fc8961240845e3c7
