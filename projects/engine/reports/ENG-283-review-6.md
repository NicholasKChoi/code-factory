# ENG-283 review 6

- Ticket: ENG-283 (Port checkout.sh to checkout.py), Feature, risk high. First review (no delta mode).
- Branch `eng-283-port-checkout`, tip 831f116b7c2d35cbfddbe8d79f1ea82eb99ec10c, one commit on origin/main (421181e4).
- Scratch: `review-eng-283-port-checkout` (created by `checkout.sh scratch` at the tip).

## Blocking findings

None.

## Port equivalence (checkout.sh at 421181e4 against checkout.py)

I read both files side by side, function by function: load_context/load_factory/worktree_root, valid_branch, kind_of, blocked_ancestor, refuse_inside_checkout, walk_checkouts (sorting, `.tmp-*` skip, symlink skip, die on unlistable dir), cleanup_parents, on_exit, make_tmp, move_into_place, check_fetch_limit, https_form, fetch_attempt, fetch_origin (the retry statuses, the fallback, and convert's non-strict `|| warn` form), clone_into_tmp, drop_origin_refs, set_clone_config, branch_source, fetch_branch, is_dirty, untracked_hit (including the quirk where a failed ls-files read counts as untracked), is_ancestor, decide_reconcile, guard_replay, replay, undo_replay, reconcile, reconcile_existing (the order of fetch_base and reconcile on the branch), resolve_base, fetch_base, check_task_target, all six cmd_* functions, clear_scratch_path, remove_path, read_rows, judge_checkout, report_stale_admin_dirs, mount_points, classify_legacy, convert_worktree, and convert_one.
- I found no inverted condition, changed exit code, or changed stdout line. Three bash behaviors are kept on purpose: errexit is disabled in condition context (untracked_hit, replay, and remove_path inside `if`/`||`), the `|| true` reads (head_ref, prev, project_of), and the `${x:-default}` empty-as-unset env handling. The Python keeps each of them.
- The module docstring is the old header with only `checkout.sh` changed to `checkout.py`; I diffed it line by line. The header never stated the `bash` rerun text, so no docstring line had to change for it.
- Every value that decides a removal still fails closed (LESSONS "A check that guards a destructive step fails closed"):
  - read_rows dies on any callee failure, including 127 for a missing callee.
  - A failed tag or project read in kind_of or project_of yields `untagged` or a mismatch, so the checkout is kept.
  - walk_checkouts dies on an unlistable dir.
  - remove_path checks the path is gone (`lexists`) after the removal.
- Signals: `_on_signal` forwards SIGTERM to a running child and exits 128+n once the child ends; with no child running it raises SystemExit. `main`'s `finally` sets both signals to ignore, then runs on_exit. Inside a handler, `Popen.poll` takes `_waitpid_lock` non-blocking, so there is no deadlock when the signal lands in `wait()`.

## Acceptance criteria

1. pass - The model passes on both impls with `scripts/checkout.sh` absent.
   - `checkout.json` origin.commit is 421181e4 (the base tip).
   - `modelcheck._sh_path` falls back to the archived copy because the live `.sh` is gone.
   - `test_checkout_model.py:573` checks: the file is absent from the tree, `rev-parse` resolves origin.commit, `merge-base --is-ancestor` holds, and the blob matches the parent of the newest commit that touches the path.
   - Mutation rows [187]-[194] fail it on a stale commit, a restored `.sh`, a commit that does not resolve, and a dangling commit.
2. pass - RowsTest `test_another_projects_unreadable_archive_exits_1_removing_nothing` (another project's ARCHIVE.md set to mode 0) and CalleeTest `graph fails` (the callee exits non-zero) both give exit 1, empty stdout, and the checkout on a retired row still on disk.
   - Break [127] (an unreadable file read as no rows, `continue`) fails :2346.
3. pass - RowsTest :2328 covers a branch that is live in one project and archived in a project read later; break [121] (last row wins) fails it.
   - CalleeTest :2438 covers a two-field line adding nothing.
   - The retired and archived removals are covered by the model's task-retired and task-archived states.
4. pass - judge order is kind first, then rows (`checkout.py:1039-1057`). The symlinked `.git` case is new at :2350. The legacy, debug, scratch-own and scratch-other, live, no-row, and retired cases are model states, now run on the `.py`.
5. pass - clear_scratch_path matches the base case for case (`:945-966`). The pre-existing scratch refusal tests now run the `.py`. The new :2358 test covers `could not remove` with exit 1, the tag left in place, and no tmp dir.
6. pass - cmd_remove and clean_remove match the base. The pre-existing tests now run the `.py`.
7. pass - die_legacy and cmd_convert use `python3 '{SELF}' convert '{factory}'` with SELF realpath'd.
   - `co()` now asserts that no stdout or stderr line matches `\bbash\b|checkout\.sh` (`test_checkout.py:72`).
   - The GitStderrTest `failed:` count and the wrapper-`git` tests carry over with the new prefix.
8. pass - reconcile and replay logic is unchanged. The race on an empty dir is covered twice: `test_target_appearing_during_create_is_never_replaced` (its "empty" maker, caught by the pre-move lexists check), and MoveTest :2533 (`rename_noreplace` with `RENAME_NOREPLACE`; break [181], a plain `os.rename`, fails it).
9. pass - SignalTest :2490 has four subtests: task and scratch, each during the clone and during the fetch.
   - Each case asserts exit 143, the sleeper git gone, no `.tmp-*` dir, the target absent, and no `a` dir for `a/b`.
   - Teardown kills the process group with `os.killpg`, tolerates ProcessLookupError, then asserts the recorded sleeper is gone (CLAUDE.md teardown rule).
   - Break [167] (handler installed for SIGINT only) fails it.
10. pass - fetch_attempt, fetch_origin, and https_form match the base: statuses (124, 137, 128), `--kill-after=5`, `GIT_TERMINAL_PROMPT=0`, a single retry, and the fallback warning. FetchBoundTest now runs the `.py`.
11. pass - CalleeTest :2414 covers the py, sh, and both→py forms with identical logged args. :2424 covers code-repo missing, graph missing, and graph failing: exit 1, no stdout, every stderr line prefixed, and nothing removed.
12. pass - classify_legacy keeps the base's judge order (broken, other, the gitdir-not-under-worktrees check, operation, detached, branch, differs). The mount check runs before load_origin and before any change. The ConvertCase tests now run the `.py`.
13. pass - assert_no_gh_call_and_origin_untouched is kept. Every pre-existing test edit falls under Scope 3's rule (script path, prefix, rerun text, allow-rule form, failure texts, header-doc reading through `ast.get_docstring`). The one added assertion in `co()` strengthens the tests; it removes nothing.
    - The `logging_plugin` stub in `test_run_pass.py` now exits with a given body's status instead of falling through to the real script. The only body ever passed always exits (`test_checkout_after_open_fails`), so no assertion's meaning changes.
14. pass - each caller's failure message is tested and names `.py`:
    - `test_gate.py:153`, `:162`
    - `test_rebase.py:109`, `:120`
    - `test_rebases.py:329`
    - `test_run_pass.py:1029`, `:1040`

    Each test also asserts `checkout.sh` is absent. The implementer's step-0 search for parsers found none, and my grep of `scripts/` agrees: the lines are only produced, never parsed.
15. pass - `git grep checkout.sh` outside `migrations/` finds only the model's `origin.path`, the model test, the `test_fetch_wording.py` sample prose, and the `assertNotIn` guards.
    - Every prompt call line is now `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.py ...`. Exit-meaning sentences are unchanged.
    - `commands.lint` passes; I ran it myself. It includes test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check.
16. pass - no INVARIANTS.md regressions (see below).

## Invariants touched

- Merging stays gated: holds. checkout.py's only `gh` use is `gh auth git-credential` as a credential helper; it has no `gh pr`.
- Rules agree across agents: holds. Every statement naming the script across `agents/`, `commands/`, `pipelines/`, and `references/` changed in the same commit; none was left on `.sh`. The `checkout` entry in `allow.py` already emits the python3 form.
- Plugin paths stay portable: holds. Every call line uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: holds. No template field, state format, or stateVersion changed. `migrations/005` resolves `checkout` through its resolver and is frozen.

## Mutation record

- `mutation-items.py check <task checkout> origin/main ENG-283-implementer-5.md` exited 0. Its only output is the expected skip of `models/checkout.json` (not a test file).
- I read the claim rows for the new tests (RowsTest, CalleeTest, SignalTest, MoveTest, the model origin.commit test, and the gate, rebase, rebases, and run-pass failure-path tests). Each claim's failing `file:line` is an assertion that checks that claim.
- The record is split: breaks [43]-[56] and [79] ran at 831f116b; the rest ran at 3bfc6b72 against identical item lines. The implementer states that only lines after `test_checkout.py:2499` moved, and the only change between the two is the SignalTest rewrite, which was re-run at the tip.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- `scripts/checkout.py:523` `https_form` duplicates `scripts/push.py:50`, as the base did ("same rule as push.py"). The ticket keeps that comment, so a shared helper would be a follow-up, not part of this port.
- `scripts/checkout.py:489-490` reports any non-EEXIST `renameat2` failure (EXDEV, EACCES) as `lost a race`, the same as the base's `mv -nT ... || true`. The exit code (1) is right; only the message is misleading. This quirk is kept on purpose; it could be a BACKLOG follow-up.
- `scripts/checkout.py:1279` catches only OSError. Any other exception would print an unprefixed traceback with exit 1. I found no input that reaches one (all I/O uses surrogateescape).

## Coverage

- Reviewed: all 38 files in `git diff origin/main...HEAD`. `scripts/checkout.py` was read in full against the base `scripts/checkout.sh`; the prompt and doc diffs were read line by line. The caller message changes in gate.py, rebases.py, run-pass.py, batch.py, code-repo.py, and rebase.sh were read with their surrounding code, along with every new or edited test.
- Checked: `plugin.script_cmd` resolution, and `modelcheck._sh_path`'s fallback to the archived copy.
- Docs: I checked each Doc claim against the code. The `code-repo.py` docstring and `docs/guide.md:160` hold by `set_clone_config`; the `checkout.py` signal comment holds by `_on_signal` and `run`.
- Not run, by design: acceptance tests (acceptance-test owns them). I relied on the implementer's run: test-parallel, 154/154 modules passed.
- UI inspection: not run; `commands.preview` is empty (no browser UI).
- REVIEW.md: none at the repo root. The REPO.md Review checklist sections Every diff, Engine prompts, and Scripts were applied. Scripts: the usage header matches argument parsing and exit codes, git commands run in the code repo or the target clone by explicit `-C`, there is no PATH or login-shell reliance beyond `python3`, `git`, `timeout`, `rm`, and `mv` by name (the base already relied on these), and the destructive steps are traced above.

## Verdict

verdict: APPROVE
tip: 831f116b7c2d35cbfddbe8d79f1ea82eb99ec10c
