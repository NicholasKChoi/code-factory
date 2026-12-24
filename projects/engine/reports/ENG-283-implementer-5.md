# ENG-283 implementer report 5

- Ticket: ENG-283 (Port checkout.sh to checkout.py), first implementation pass (no Rework section).
- Branch: `eng-283-port-checkout`, one commit on `origin/main` (421181e4).
- Tip: 831f116b7c2d35cbfddbe8d79f1ea82eb99ec10c
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-283-port-checkout

## Files touched

- `scripts/checkout.py`: new. A stdlib port of checkout.sh. Its module docstring is the old header with the name changed, plus the `python3 '<self>' convert` rerun text.
- `scripts/checkout.sh`: deleted.
- `scripts/rebase.sh`: the call lines become `python3 "$here/checkout.py"`, and the `scratch` stop reasons and the `cleanup:` remove line name `checkout.py`.
- `scripts/gate.py`, `scripts/rebases.py`, `scripts/run-pass.py`, `scripts/batch.py`: the messages and docstrings that named `checkout.sh` now name `checkout.py`.
- `scripts/code-repo.py`: the docstring sentence that names the script that records the code repo.
- `agents/{acceptance-test,babysitter,debugger,designer,discovery,docs,implementer,planner,rebase,research,review,simplify,spec-gate,suite,tech-lead,ticket}.md`, `commands/manage.md`, `pipelines/debug.md`, `references/common.md`, `references/manage/merge.md`: call lines are now `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.py ...`, and prose names `checkout.py`.
- `docs/guide.md`: the code-repo lookup sentence that ENG-312 landed now names `checkout.py`.
- `tests/acceptance/models/checkout.json`: `origin.commit` set to 421181e4 (the base tip, whose checkout.sh is the last version before the deletion).
- `tests/acceptance/test_checkout_model.py`: docstring first line, plus the new `origin.commit` test.
- `tests/acceptance/test_checkout.py`: SCRIPT, prefixes, rerun text, docs and allow tests; new classes RowsTest, CalleeTest, SignalTest, MoveTest; the `co()` helper also asserts that no line names `bash` or `checkout.sh`.
- `tests/acceptance/test_task_clones_migration.py`, `test_allow.py`: script path, prefix, rerun text, and the allow-rule form.
- `tests/acceptance/test_gate.py`, `test_rebase.py`, `test_rebases.py`, `test_run_pass.py`: runs of the `.py`, the stub copies, and new failure-path tests per caller.

Searches:
- Step 0, parsers: grep for parsers of lines that name `checkout.sh` or `checkout.py` (in `gate.py`, `run-pass.py`, `rebases.py`, `drive-end.py`, `babysit.py`, `drive-loop.sh`, every `scripts/*.py`, and `commands/ agents/ references/ pipelines/`) finds none. Those files only produce such messages; nothing parses them. So no both-forms parser test applies.
- Docs: `docs/`, `README.md`, and `templates/` name the script only at `docs/guide.md:160` (ENG-312's statement), which this commit fixes.
- Left alone: `migrations/005-task-clones.sh` (frozen) and `test_fetch_wording.py` sample text (prose). `scripts/allow.py` already emits both forms.

## Tests

- Full acceptance suite, `python3 scripts/test-parallel.py` at 831f116b: 154/154 modules passed (338s).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests OK, 66 skipped because discord.py is absent locally.
- New tests and the invariants they encode:
  - Model `origin.commit`: it resolves, it is an ancestor of HEAD, `scripts/checkout.sh` is absent, and its blob matches the parent of the deleting commit.
  - `clean` reads every project's graph and archive first and fails closed: another project's unreadable ARCHIVE gives exit 1, no stdout, and nothing removed.
  - Rows merge with live winning over retired; a two-field graph line adds nothing.
  - A clone whose `.git` is a symlink is kept untagged on a retired row.
  - A scratch leftover that cannot be removed gives exit 1 `could not remove`, keeps the project tag, and leaves no tmp dir.
  - Callees resolve through `script_cmd` (py, sh, both→py) with the same args. A missing or failing callee gives exit 1, no stdout, prefixed stderr, and nothing removed.
  - SIGTERM to the group during a task or scratch clone or fetch: exit 143, git stopped, no `.tmp-*` dir, the target absent, and no new parent left.
  - `rename_noreplace` never replaces an empty dir at the target.
  - Each caller's failure message names `checkout.py` and not `checkout.sh`: gate sync stop and re-check, `rebase.sh` scratch failure and cleanup, `rebases.py` task sync, `run-pass.py` clean and implementer checkout.
- Late change: the mutation run showed that SignalTest's `communicate()` waited on pipes held open by a surviving git, so "git outlived the script" could not fail. The test now sends stderr to a file and stdout to DEVNULL and uses `proc.wait`. Amended into the commit and re-verified (break [49] below).
- No acceptance spec was added beyond `tests/acceptance` modules. The `commands.acceptance` suite belongs to acceptance-test; I ran it through test-parallel only as a pre-handoff check.

## Pre-existing tests edited

Ticket rule for all of them: Scope 3, "Tests that run or name the script change to the new file, keeping their assertions except where the text itself changed". No assertion was removed from a pre-existing test.

- `test_checkout.py`:
  - `SCRIPT` and `PREFIXED_RAW_GIT`.
  - `checkout_sh` renamed `checkout_py`.
  - The gh message (:51) and the `co()` prefix check (:71).
  - The `assert_exit5` rerun text, now `python3 '…' convert '…'` (:95).
  - The prefixes in `test_unreachable_origin_warns_and_uses_code_repo_remote_refs` (:415), `test_unwritable_root_exits_1_with_prefixed_message_only` (:441), the GitStderrTest `failed:` filter and docstring, `test_failing_git_common_dir_read_in_convert_is_prefixed` (:577), `test_usage_errors_are_exit_2_with_prefixed_message` (:692), `test_no_move_with_dirty_tree_reuses_warns_and_keeps_changes` (:1013), `test_wrong_argument_count_is_exit_2_with_prefixed_message` (:1799), and `test_bad_timeout_exits_2_before_any_fetch_for_task_scratch_and_fetch` (:2313).
  - ScratchDocsTest reads the module docstring through `ast.get_docstring`; its expected texts name `checkout.py`.
  - `test_allow_adds_a_checkout_rule_once`: rule `Bash(python3 …/checkout.py *)` and count of `checkout.py`.
  - `co()` gained one assertion (:72), with no name on any line.
- `test_task_clones_migration.py`: `SCRIPT`, `checkout_py`, the rerun text, `assert_stderr_prefixed` (:70), the usage prefix (:618), and the allow rule in `test_opt_in_detection_one_case_per_rule_shape` (:733), `test_allow_output_comes_first_…` (:761), and `test_checkout_rule_is_already_added_when_convert_hands_off_with_exit_3` (:778).
- `test_allow.py`: the with-prs/with-merge name loop (:116) and `test_merge_keeps_existing_entries_adds_both_forms_and_a_rerun_is_byte_identical` (:300), now the `python3` rule of `checkout.py`.
- `test_gate.py`: `row()` runs `scripts/checkout.py`; `stubbed_gate` takes the stub file name (default `batch-risk.py`, as before).
- `test_run_pass.py`:
  - Runs of `scripts/checkout.py`.
  - `logging_plugin` writes a Python `checkout.py` stub, with the same logging and the same body and exit semantics.
  - `test_record_order` message (:1425).
  - The two expected failure texts: `checkout.py task exit 1`, `checkout.py task printed tip`.
- `test_checkout_model.py`: the docstring's first line.

## Doc claims

- `scripts/checkout.py` module docstring: the old header with `checkout.sh`→`checkout.py` and `python3 '<self>' convert '<factory>'`. It is true by `die_legacy`/`cmd_convert` (`rerun = f"python3 '{SELF}' convert '{C.factory}'"`) and by `PREFIX`.
- `scripts/checkout.py:188`: "A SIGTERM or SIGINT while a child runs is passed on to it and acted on once it ends, so a `timeout` child can stop its own process group; outside a child it ends the script at once." True by `_on_signal` (it sends SIGTERM to `_child` when it is running, else `raise SystemExit(128 + signum)`) and by `run` (`raise SystemExit(128 + _signalled)` after the child ends).
- `scripts/checkout.py:rename_noreplace`: "Moves src to dst unless dst exists, even as an empty dir (which os.rename would replace)." True by renameat2 with `RENAME_NOREPLACE`, falling back to `os.rename` only when `dst` is absent. MoveTest and break [53] show `os.rename` replaces the empty dir.
- `scripts/checkout.py:untracked_hit`: "A failed ls-files read counts as untracked." True by its `rc != 0` branch returning True.
- `docs/guide.md:160`: "`init-state.py` and `checkout.py` tag them with that key". True by `set_clone_config` (`git config code-factory.repo C.code`).
- `scripts/code-repo.py` docstring: "init-state.py and checkout.py record the code repo". Same source.
- `scripts/batch.py`: "`checkout.py task` for each `sync` line" and "run checkout.py task on it". True by `gate.py:232` (`run_script("checkout", "task", …)`).
- `tests/acceptance/test_checkout.py` SignalTest: "Not pipes: a git left running would hold them open, and a read would wait for it." Shown by break [49]: with pipes the test passed after about 30s.
- Prompt prose: each sentence that named `checkout.sh` now names `checkout.py`, with the exit meanings unchanged. The `.py` keeps the same exits; the model passes on both impls.

## Pinned outputs

None. The ticket pins no engine-returned value.

## Mutation checks

All breaks ran in the `mutate-ENG-283` scratch (`/home/choin/git/code-factory/.claude/code-factory/worktrees/mutate-ENG-283`), created with `checkout.sh scratch` at 3bfc6b72.
- After I changed SignalTest and amended to 831f116b, I synced the scratch to 831f116b with `git fetch <task checkout> HEAD && git reset --hard FETCH_HEAD`.
- Breaks [0]-[42], [57]-[78], and [80]-[91] ran at 3bfc6b72. Their items' lines and text are identical at 831f116b; only lines after `test_checkout.py:2499` moved.
- Breaks [43]-[56] and [79] ran at 831f116b.
- No provisioning was needed: stdlib only, and the factory has no codegen.

Each break was applied by `/tmp/implementer-ENG-283/mut.py`, which then:
- ran the single test (`python3 -m unittest <id>`, `PYTHONPATH=tests/acceptance`);
- parsed the FAIL tracebacks and required a FAIL frame at the expected line;
- reset with `git checkout -- .` and checked that `git status --porcelain` was empty.

`tree-record.py` of the task checkout:
- Before the scratch: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- Before the remove: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After the remove: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.

The three match. The scratch was removed with `checkout.sh remove` (`removed …/mutate-ENG-283`).

at 831f116b7c2d35cbfddbe8d79f1ea82eb99ec10c 38b1d67abd21e1ec

| item | break | alternative | failing assertion |
|---|---|---|---|
| tests/acceptance/test_allow.py:300 | scripts/allow.py:58 `("checkout", " *")`→`("checkout", " x *")` | | tests/acceptance/test_allow.py:300 |
| tests/acceptance/test_checkout.py:51 | scripts/checkout.py:825 insert `run(["gh", "auth", "status"])` in cmd_task | | tests/acceptance/test_checkout.py:51 |
| tests/acceptance/test_checkout.py:71 | scripts/checkout.py:121 `PREFIX = "checkout: "` | | tests/acceptance/test_checkout.py:71 |
| tests/acceptance/test_checkout.py:72 | scripts/checkout.py:122 USAGE `usage: checkout.sh task` | | tests/acceptance/test_checkout.py:72 |
| tests/acceptance/test_checkout.py:95 | scripts/checkout.py:349 rerun `python '{SELF}'` | | tests/acceptance/test_checkout.py:95 |
| tests/acceptance/test_checkout.py:415 | scripts/checkout.py:176 `"warning: "` | | tests/acceptance/test_checkout.py:415 |
| tests/acceptance/test_checkout.py:441 | scripts/checkout.py:476 tmp-dir die → `raise SystemExit(1)` (no message) | | tests/acceptance/test_checkout.py:441 |
| tests/acceptance/test_checkout.py:577 | scripts/checkout.py:1257 common-dir die written unprefixed | | tests/acceptance/test_checkout.py:577 |
| tests/acceptance/test_checkout.py:692 | scripts/checkout.py:185 usage → `raise SystemExit(2)` (no message) | | tests/acceptance/test_checkout.py:692 |
| tests/acceptance/test_checkout.py:1013 | scripts/checkout.py:176 `"warning: "` | | tests/acceptance/test_checkout.py:1013 |
| tests/acceptance/test_checkout.py:1799 | scripts/checkout.py:122 `Usage: ` | | tests/acceptance/test_checkout.py:1799 |
| tests/acceptance/test_checkout.py:2088 | scripts/allow.py:58 add a second entry `("checkout", " x *")` | | tests/acceptance/test_checkout.py:2088 |
| tests/acceptance/test_checkout.py:2313 | scripts/checkout.py:519 `must be`→`should be` | | tests/acceptance/test_checkout.py:2313 |
| tests/acceptance/test_checkout.py:2328 | scripts/checkout.py:1029 add `live.discard(b)` after `retired.add(b)` | the last row read wins over a live one | tests/acceptance/test_checkout.py:2334 |
| claim tests/acceptance/test_checkout.py:2328 a live row here keeps a branch | scripts/checkout.py:1050 `elif b in live:`→`elif False:` | | tests/acceptance/test_checkout.py:2334 |
| claim tests/acceptance/test_checkout.py:2328 archived in a project read later | scripts/checkout.py:1029 add `live.discard(b)` (later archive overrides) | last row wins | tests/acceptance/test_checkout.py:2334 |
| tests/acceptance/test_checkout.py:2332 | scripts/graph.py:322 archive path `ARCHIVE2.md` | | tests/acceptance/test_checkout.py:2332 |
| tests/acceptance/test_checkout.py:2334 | scripts/checkout.py:1050 `elif b in live:`→`elif False:` | | tests/acceptance/test_checkout.py:2334 |
| tests/acceptance/test_checkout.py:2335 | scripts/checkout.py:1051 after the live-row kept line, `shutil.rmtree(path + "/.git")` | | tests/acceptance/test_checkout.py:2335 |
| tests/acceptance/test_checkout.py:2337 | scripts/checkout.py:1021 unreadable rows → `continue` | the failure treated as no rows | tests/acceptance/test_checkout.py:2346 |
| claim tests/acceptance/test_checkout.py:2337 another project's unreadable archive | scripts/checkout.py:1017 glob only `projects/<own slug>/` | | tests/acceptance/test_checkout.py:2346 |
| claim tests/acceptance/test_checkout.py:2337 exits 1 | scripts/checkout.py:1022 `die(4, …)` | | tests/acceptance/test_checkout.py:2346 |
| claim tests/acceptance/test_checkout.py:2337 removing nothing | scripts/checkout.py:1021 rm_rf every checkout before the die | | tests/acceptance/test_checkout.py:2348 |
| tests/acceptance/test_checkout.py:2346 | scripts/checkout.py:1022 `die(4, …)` | | tests/acceptance/test_checkout.py:2346 |
| tests/acceptance/test_checkout.py:2347 | scripts/checkout.py:1021 record the failure and `continue`; die at the end of cmd_clean after judging | | tests/acceptance/test_checkout.py:2347 |
| tests/acceptance/test_checkout.py:2348 | scripts/checkout.py:1021 rm_rf every checkout before the die | | tests/acceptance/test_checkout.py:2348 |
| tests/acceptance/test_checkout.py:2350 | scripts/checkout.py:367 drop the `islink(.git)` → untagged check | | tests/acceptance/test_checkout.py:2355 |
| claim tests/acceptance/test_checkout.py:2350 a clone whose git is a symlink is kept | scripts/checkout.py:367 drop the `islink(.git)` check | | tests/acceptance/test_checkout.py:2355 |
| claim tests/acceptance/test_checkout.py:2350 untagged | scripts/checkout.py:1057 reason `(symlinked .git)` | | tests/acceptance/test_checkout.py:2355 |
| claim tests/acceptance/test_checkout.py:2350 on a retired row | scripts/checkout.py:1056 untagged checkout on a retired row → clean_remove | | tests/acceptance/test_checkout.py:2355 |
| tests/acceptance/test_checkout.py:2355 | scripts/checkout.py:367 drop the `islink(.git)` check | | tests/acceptance/test_checkout.py:2355 |
| tests/acceptance/test_checkout.py:2356 | scripts/checkout.py:1057 `os.remove(path + "/.git")` after the kept line | | tests/acceptance/test_checkout.py:2356 |
| tests/acceptance/test_checkout.py:2358 | scripts/checkout.py:965 ignore the remove_path failure in clear_scratch_path | | tests/acceptance/test_checkout.py:2365 |
| claim tests/acceptance/test_checkout.py:2358 a scratch leftover that cannot be removed | scripts/checkout.py:965 ignore the remove_path failure | | tests/acceptance/test_checkout.py:2365 |
| claim tests/acceptance/test_checkout.py:2358 exits 1 | scripts/checkout.py:966 `die(4, …)` | | tests/acceptance/test_checkout.py:2365 |
| tests/acceptance/test_checkout.py:2365 | scripts/checkout.py:966 `die(4, …)` | | tests/acceptance/test_checkout.py:2365 |
| tests/acceptance/test_checkout.py:2366 | scripts/checkout.py:962 unset `code-factory.project` before the remove | | tests/acceptance/test_checkout.py:2366 |
| tests/acceptance/test_checkout.py:2367 | scripts/checkout.py:993-995 make_tmp before clear_scratch_path, and :449 on_exit `if False:` | | tests/acceptance/test_checkout.py:2367 |
| tests/acceptance/test_checkout.py:2414 | scripts/checkout.py:288 prefer `<name>.sh` over the `.py` script_cmd picks | `.sh` when both | tests/acceptance/test_checkout.py:2421 |
| claim tests/acceptance/test_checkout.py:2414 each callee runs in the form script_cmd picks | scripts/checkout.py:288 prefer `.sh` when it exists | `.sh` when both | tests/acceptance/test_checkout.py:2421 |
| claim tests/acceptance/test_checkout.py:2414 with the same arguments | scripts/checkout.py:324 `script("code-repo", C.factory + "/")` | | tests/acceptance/test_checkout.py:2421 |
| tests/acceptance/test_checkout.py:2417 | scripts/checkout.py:288 a `bash <name>.sh` command run as `python3 <name>.py` | | tests/acceptance/test_checkout.py:2420 |
| tests/acceptance/test_checkout.py:2420 | scripts/checkout.py:1020 `graph list branch` without `status` | | tests/acceptance/test_checkout.py:2420 |
| tests/acceptance/test_checkout.py:2421 | scripts/checkout.py:324 `C.factory + "/"` | | tests/acceptance/test_checkout.py:2421 |
| tests/acceptance/test_checkout.py:2424 | scripts/checkout.py:1021 status 127 read as no rows | missing callee treated as empty | tests/acceptance/test_checkout.py:2432 |
| claim tests/acceptance/test_checkout.py:2424 a missing callee | scripts/checkout.py:290 missing script returns `0, "", ""` | | tests/acceptance/test_checkout.py:2432 |
| claim tests/acceptance/test_checkout.py:2424 or failing callee | scripts/checkout.py:1021 `if rc != 0:`→`if False:` | | tests/acceptance/test_checkout.py:2432 |
| claim tests/acceptance/test_checkout.py:2424 exits 1 | scripts/checkout.py:1022 `die(4, …)` | | tests/acceptance/test_checkout.py:2432 |
| claim tests/acceptance/test_checkout.py:2424 removing nothing | scripts/checkout.py:1021 and :326 rm_rf the checkouts before each die | | tests/acceptance/test_checkout.py:2436 |
| tests/acceptance/test_checkout.py:2430 | scripts/checkout.py:1021 status 127 read as no rows | | tests/acceptance/test_checkout.py:2432 |
| tests/acceptance/test_checkout.py:2432 | scripts/checkout.py:1022 `die(4, …)` | | tests/acceptance/test_checkout.py:2432 |
| tests/acceptance/test_checkout.py:2433 | scripts/checkout.py:1021 die deferred to after judging | | tests/acceptance/test_checkout.py:2433 |
| tests/acceptance/test_checkout.py:2435 | scripts/checkout.py:325 code-repo stderr written unprefixed | | tests/acceptance/test_checkout.py:2435 |
| tests/acceptance/test_checkout.py:2436 | scripts/checkout.py:1021 and :326 rm_rf before the die | | tests/acceptance/test_checkout.py:2436 |
| tests/acceptance/test_checkout.py:2438 | scripts/checkout.py:1025 two-field lines read with status `integrated` | | tests/acceptance/test_checkout.py:2444 |
| claim tests/acceptance/test_checkout.py:2438 a graph line with fewer than three fields adds nothing | scripts/checkout.py:1025 two-field lines read with status `in_progress` | | tests/acceptance/test_checkout.py:2444 |
| tests/acceptance/test_checkout.py:2444 | scripts/checkout.py:1025 two-field lines read as `integrated` | | tests/acceptance/test_checkout.py:2444 |
| tests/acceptance/test_checkout.py:2488 | scripts/checkout.py:195 no forwarding (`if False:`), :218-219 child left running (`pass`), :201 `SystemExit(1)` | | tests/acceptance/test_checkout.py:2488 |
| tests/acceptance/test_checkout.py:2490 | scripts/checkout.py:573 clone args `--no-checkout -q` (git never matched mid-clone) | | tests/acceptance/test_checkout.py:2509 |
| claim tests/acceptance/test_checkout.py:2490 sigterm | scripts/checkout.py:1272 handler installed for SIGINT only | Python default SIGTERM action | tests/acceptance/test_checkout.py:2513 |
| claim tests/acceptance/test_checkout.py:2490 during the clone | scripts/checkout.py:573 clone args reordered | | tests/acceptance/test_checkout.py:2509 |
| claim tests/acceptance/test_checkout.py:2490 or fetch | scripts/checkout.py:539 fetch args `--prune -q` | | tests/acceptance/test_checkout.py:2509 |
| claim tests/acceptance/test_checkout.py:2490 stops git | scripts/checkout.py:195 `if False:` and :218-219 `pass` (child left running) | | tests/acceptance/test_checkout.py:2514 |
| claim tests/acceptance/test_checkout.py:2490 removes the tmp dir | scripts/checkout.py:224 `os._exit(128 + _signalled)` | exit without cleanup | tests/acceptance/test_checkout.py:2515 |
| claim tests/acceptance/test_checkout.py:2490 and any new parent | scripts/checkout.py:845 `os.makedirs(os.path.dirname(path))` before make_tmp | | tests/acceptance/test_checkout.py:2517 |
| tests/acceptance/test_checkout.py:2497 | scripts/checkout.py:573 clone args reordered | | tests/acceptance/test_checkout.py:2509 |
| tests/acceptance/test_checkout.py:2509 | scripts/checkout.py:539 fetch args reordered | | tests/acceptance/test_checkout.py:2509 |
| tests/acceptance/test_checkout.py:2510 | scripts/checkout.py:474 tmp dir made under /tmp/implementer-ENG-283 | | tests/acceptance/test_checkout.py:2510 |
| tests/acceptance/test_checkout.py:2513 | scripts/checkout.py:224 `raise SystemExit(1)` | | tests/acceptance/test_checkout.py:2513 |
| tests/acceptance/test_checkout.py:2514 | scripts/checkout.py:195 `if False:` and :218-219 `pass` | | tests/acceptance/test_checkout.py:2514 |
| tests/acceptance/test_checkout.py:2515 | scripts/checkout.py:224 `os._exit(128 + _signalled)` | | tests/acceptance/test_checkout.py:2515 |
| tests/acceptance/test_checkout.py:2516 | scripts/checkout.py:845 `os.makedirs(path)` before make_tmp | | tests/acceptance/test_checkout.py:2516 |
| tests/acceptance/test_checkout.py:2517 | scripts/checkout.py:845 `os.makedirs(os.path.dirname(path), exist_ok=True)` before make_tmp | | tests/acceptance/test_checkout.py:2517 |
| tests/acceptance/test_checkout.py:2533 | scripts/checkout.py:486 `os.rename(src, dst); return` before renameat2 | os.rename | tests/acceptance/test_checkout.py:2537 |
| claim tests/acceptance/test_checkout.py:2533 the move never replaces an empty dir that appeared at the target | scripts/checkout.py:486 `os.rename(src, dst)` | os.rename | tests/acceptance/test_checkout.py:2537 |
| tests/acceptance/test_checkout.py:2537 | scripts/checkout.py:486 `os.rename(src, dst)` | os.rename | tests/acceptance/test_checkout.py:2537 |
| tests/acceptance/test_checkout.py:2538 | scripts/checkout.py:489-490 the refusal empties src | | tests/acceptance/test_checkout.py:2538 |
| tests/acceptance/test_checkout.py:2541 | scripts/checkout.py:486 `shutil.copytree(src, dst)` when dst is absent | copy instead of move | tests/acceptance/test_checkout.py:2541 |
| tests/acceptance/test_checkout.py:2542 | scripts/checkout.py:487-488 empty dst after a successful move | | tests/acceptance/test_checkout.py:2542 |
| tests/acceptance/test_checkout_model.py:573 | tests/acceptance/models/checkout.json:3 `origin.commit` → 97dba70b (an older ancestor with a different checkout.sh blob) | stale origin.commit | tests/acceptance/test_checkout_model.py:582 |
| claim tests/acceptance/test_checkout_model.py:573 origin commit holds the last shell original | checkout.json:3 `origin.commit` → 97dba70b | stale origin.commit | tests/acceptance/test_checkout_model.py:582 |
| claim tests/acceptance/test_checkout_model.py:573 the tree has none | scripts/checkout.sh restored from 421181e4 | | tests/acceptance/test_checkout_model.py:576 |
| tests/acceptance/test_checkout_model.py:575 | checkout.json:3 path `scripts/checkout2.sh` | | tests/acceptance/test_checkout_model.py:575 |
| tests/acceptance/test_checkout_model.py:576 | scripts/checkout.sh restored from 421181e4 | | tests/acceptance/test_checkout_model.py:576 |
| tests/acceptance/test_checkout_model.py:577 | checkout.json:3 `origin.commit` → 40 zeros | | tests/acceptance/test_checkout_model.py:577 |
| tests/acceptance/test_checkout_model.py:579 | checkout.json:3 `origin.commit` → a dangling `git commit-tree HEAD^{tree}` commit | | tests/acceptance/test_checkout_model.py:579 |
| tests/acceptance/test_checkout_model.py:582 | checkout.json:3 `origin.commit` → 97dba70b | | tests/acceptance/test_checkout_model.py:582 |
| tests/acceptance/test_gate.py:153 | scripts/gate.py:259 the sync-stop needs_you → `pass` | | tests/acceptance/test_gate.py:157 |
| claim tests/acceptance/test_gate.py:153 a failed sync stop | scripts/gate.py:259 → `pass` | | tests/acceptance/test_gate.py:157 |
| claim tests/acceptance/test_gate.py:153 names checkout.py | scripts/gate.py:259 `(checkout exit` | | tests/acceptance/test_gate.py:159 |
| tests/acceptance/test_gate.py:157 | scripts/gate.py:259 → `pass` | | tests/acceptance/test_gate.py:157 |
| tests/acceptance/test_gate.py:159 | scripts/gate.py:259 `(checkout exit` | | tests/acceptance/test_gate.py:159 |
| tests/acceptance/test_gate.py:160 | scripts/gate.py:259 append `; checkout.sh` | | tests/acceptance/test_gate.py:160 |
| tests/acceptance/test_gate.py:162 | scripts/gate.py:435 the re-check needs_you → `pass` | | tests/acceptance/test_gate.py:169 |
| claim tests/acceptance/test_gate.py:162 a failed re-check | scripts/gate.py:435 → `pass` | | tests/acceptance/test_gate.py:169 |
| claim tests/acceptance/test_gate.py:162 names checkout.py | scripts/gate.py:435 `re-check: checkout task exit` | | tests/acceptance/test_gate.py:171 |
| tests/acceptance/test_gate.py:165 | scripts/gate.py:255 `if code == 0:`→`if code != 0:` | | tests/acceptance/test_gate.py:165 |
| tests/acceptance/test_gate.py:169 | scripts/gate.py:435 → `pass` | | tests/acceptance/test_gate.py:169 |
| tests/acceptance/test_gate.py:171 | scripts/gate.py:435 `checkout task exit` | | tests/acceptance/test_gate.py:171 |
| tests/acceptance/test_gate.py:172 | scripts/gate.py:435 `stays tested; checkout.sh` | | tests/acceptance/test_gate.py:172 |
| tests/acceptance/test_rebase.py:109 | scripts/rebase.sh:263 `stop failed 3 0` | | tests/acceptance/test_rebase.py:115 |
| claim tests/acceptance/test_rebase.py:109 a failed scratch call | scripts/rebase.sh:263 `stop failed 3 0` | | tests/acceptance/test_rebase.py:115 |
| claim tests/acceptance/test_rebase.py:109 names checkout.py | scripts/rebase.sh:263 `"checkout scratch:` | | tests/acceptance/test_rebase.py:116 |
| tests/acceptance/test_rebase.py:115 | scripts/rebase.sh:263 `stop failed 3 0` | | tests/acceptance/test_rebase.py:115 |
| tests/acceptance/test_rebase.py:116 | scripts/rebase.sh:263 `"checkout scratch:` | | tests/acceptance/test_rebase.py:116 |
| tests/acceptance/test_rebase.py:118 | scripts/rebase.sh:263 `{ echo checkout.sh >&2; stop …; }` | | tests/acceptance/test_rebase.py:118 |
| tests/acceptance/test_rebase.py:120 | scripts/rebase.sh:218-219 cleanup echo → `\|\| true` | | tests/acceptance/test_rebase.py:128 |
| claim tests/acceptance/test_rebase.py:120 a failed scratch remove | scripts/rebase.sh:218-219 → `\|\| true` | | tests/acceptance/test_rebase.py:128 |
| claim tests/acceptance/test_rebase.py:120 names checkout.py | scripts/rebase.sh:219 `"cleanup: checkout remove` | | tests/acceptance/test_rebase.py:128 |
| tests/acceptance/test_rebase.py:128 | scripts/rebase.sh:219 `"cleanup: checkout remove` | | tests/acceptance/test_rebase.py:128 |
| tests/acceptance/test_rebase.py:130 | scripts/rebase.sh:219 `{ echo checkout.sh >&2; echo …; }` | | tests/acceptance/test_rebase.py:130 |
| tests/acceptance/test_rebases.py:329 | scripts/rebases.py:420 `if err:`→`if False:` | | tests/acceptance/test_rebases.py:334 |
| claim tests/acceptance/test_rebases.py:329 a failed task sync | scripts/rebases.py:420 `if False:` | | tests/acceptance/test_rebases.py:334 |
| claim tests/acceptance/test_rebases.py:329 names checkout.py | scripts/rebases.py:406 `checkout task exit` | | tests/acceptance/test_rebases.py:334 |
| tests/acceptance/test_rebases.py:334 | scripts/rebases.py:406 `checkout task exit` | | tests/acceptance/test_rebases.py:334 |
| tests/acceptance/test_rebases.py:335 | scripts/rebases.py:421 drop the `r.issue` line | | tests/acceptance/test_rebases.py:335 |
| tests/acceptance/test_rebases.py:336 | scripts/rebases.py:422 add `r.log("ran checkout.sh")` | | tests/acceptance/test_rebases.py:336 |
| tests/acceptance/test_run_pass.py:1029 | scripts/run-pass.py:1254 `raise SystemExit(3)` | | tests/acceptance/test_run_pass.py:1036 |
| claim tests/acceptance/test_run_pass.py:1029 a failed checkout clean | scripts/run-pass.py:1254 `raise SystemExit(3)` | | tests/acceptance/test_run_pass.py:1036 |
| claim tests/acceptance/test_run_pass.py:1029 names checkout.py | scripts/run-pass.py:1254 `checkout clean exit` | | tests/acceptance/test_run_pass.py:1037 |
| tests/acceptance/test_run_pass.py:1036 | scripts/run-pass.py:1254 `raise SystemExit(3)` | | tests/acceptance/test_run_pass.py:1036 |
| tests/acceptance/test_run_pass.py:1037 | scripts/run-pass.py:1254 `checkout clean exit` | | tests/acceptance/test_run_pass.py:1037 |
| tests/acceptance/test_run_pass.py:1038 | scripts/run-pass.py:1254 print `checkout.sh` to stderr before the raise | | tests/acceptance/test_run_pass.py:1038 |
| tests/acceptance/test_run_pass.py:1040 | scripts/run-pass.py:769 `return False`→`raise SystemExit(3)` | | tests/acceptance/test_run_pass.py:1047 |
| claim tests/acceptance/test_run_pass.py:1040 a failed implementer checkout | scripts/run-pass.py:769 drop `return False` (the implementer runs anyway) | | tests/acceptance/test_run_pass.py:1048 |
| claim tests/acceptance/test_run_pass.py:1040 names checkout.py | scripts/run-pass.py:768 `checkout exit` | | tests/acceptance/test_run_pass.py:1049 |
| tests/acceptance/test_run_pass.py:1047 | scripts/run-pass.py:769 `raise SystemExit(3)` | | tests/acceptance/test_run_pass.py:1047 |
| tests/acceptance/test_run_pass.py:1048 | scripts/run-pass.py:769 drop `return False` | | tests/acceptance/test_run_pass.py:1048 |
| tests/acceptance/test_run_pass.py:1049 | scripts/run-pass.py:768 `checkout exit` | | tests/acceptance/test_run_pass.py:1049 |
| tests/acceptance/test_run_pass.py:1051 | scripts/run-pass.py:768 add a second handoff `was checkout.sh` | | tests/acceptance/test_run_pass.py:1051 |
| tests/acceptance/test_run_pass.py:1425 | scripts/run-pass.py:1054 an extra `checkout task` call before `set_row(in_review)` | checkout before the row | tests/acceptance/test_run_pass.py:1425 |
| tests/acceptance/test_task_clones_migration.py:70 | scripts/checkout.py:185 usage prints the prefixed text, then an unprefixed line | | tests/acceptance/test_task_clones_migration.py:70 |
| tests/acceptance/test_task_clones_migration.py:618 | scripts/checkout.py:185 usage → `raise SystemExit(2)` | | tests/acceptance/test_task_clones_migration.py:618 |
| tests/acceptance/test_task_clones_migration.py:733 | scripts/allow.py:58 `("checkout", " x *")` | | tests/acceptance/test_task_clones_migration.py:733 |
| tests/acceptance/test_task_clones_migration.py:761 | scripts/allow.py:58 `("checkout", " x *")` | | tests/acceptance/test_task_clones_migration.py:761 |
| tests/acceptance/test_task_clones_migration.py:778 | scripts/allow.py:58 `("checkout", " x *")` | | tests/acceptance/test_task_clones_migration.py:778 |

## Codegen, build, lint

- `codegen`: not set. `build`: not set.
- `commands.lint` (through run-command.py) at 831f116b: pass.
  - `bash -n` on every script.
  - `py_compile`.
  - `shellcheck -S warning` (`/usr/bin/shellcheck`): clean.
  - `test_allow_coverage` 20 OK.
  - `test_load_budget` 8 OK.
  - `migration-check.py` rc 0.
- Every stage ran; no acceptance spec is blocked.

## Invariant check

- Merging stays gated: upheld. checkout.py runs no `gh` (break [1] shows the fake `gh` fails a test that calls it), and no `gh pr` anywhere in the diff.
- Rules agree across agents: upheld. Every prompt call line and sentence naming the script changed in the same commit, and a grep for `checkout.sh` in `commands/ agents/ pipelines/ references/` finds none.
- Plugin paths stay portable: upheld. Every call line is `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.py …`.
- State upgrades are never skipped: upheld. No template field, state format, or `stateVersion` changes; `templates/` names no script.

## Unverified assumptions added

- None added to the ticket. The move uses glibc's `renameat2(…, RENAME_NOREPLACE)` through ctypes, falling back to the explicit before-and-after lexists checks with `os.rename` on ENOSYS/EINVAL. MoveTest exercises it against the real kernel with no fake.
- The SIGTERM test relies on coreutils `timeout` putting itself in its own process group (9.4 here). The test exercises the real binary; it is not faked.

## Defects fixed in code this ticket adds

- `tests/acceptance/test_checkout.py` SignalTest: with pipes, a git that outlived the script held the pipes open, so `communicate()` waited it out and "git outlived the script" could never fail. The test now uses a stderr file and `proc.wait`, and break [49] fails it at :2514.
- `scripts/checkout.py` convert_worktree: the move runs `mv -T --` and the `.git` file removal runs `rm -f --`, by name through PATH, so the migration test's fake `mv` reaches it. The case is `test_task_clones_migration` ConvertSafety `test_failed_move_of_the_new_git_restores_the_original_git_file`.

## Out-of-scope findings

None. No quirk in the `.sh` needed a BACKLOG follow-up.

## Verdict

verdict: needs_review
tip: 831f116b7c2d35cbfddbe8d79f1ea82eb99ec10c
