# ENG-294 review 4

- Branch `eng-294-port-upgrade-plan`, tip c4dc707f9485f8fcbd1453b4e82a5934e8e3a06f, base `origin/main` 979b61a172808224a5abb6b0e327ca726c43bd92 (one commit). Full review (first review of this ticket's code).
- Scratch: `review-eng-294-port-upgrade-plan` (checkout.sh scratch, exit 0).

## Blocking findings

None.

## Acceptance criteria

1. pass: `models/upgrade-plan.json` loads under `ModelCase` (`test_upgrade_plan_model.py`). It has `exits` [0, 2, 4], each used (0: plan-pending-*, plan-nothing-pending; 2: usage, plan-no-repo-md, plan-lock-unusable, outside-*; 4: plan-guard-*). `origin.commit` is the PR base 979b61a, `kind` stateful. The states cover each header outcome: nothing-pending, pending-full, pending-stop, guard-other-project, guard-design-lane, and the error states (usage, no-repo-md, lock-unusable, outside-project). `_run_transition` copies the impl and its callees (from the archive for `sh`, the live tree for `py`) into a per-test plugin dir whose `migrations/` the builders fill, so both impls read the same migrations dir. The same pattern is in `test_state_version_model.py:27`. Stdout patterns use `\S+/migrations/` and `\S+/projects/...`. `scripts/upgrade-plan.sh` is deleted, and `test_upgrade_plan_model.py:206` and `test_upgrade_plan.py:173` fail if it exists. I did not run the acceptance tests (that is acceptance-test's job). The implementer records both impls passing: 50 tests OK.
2. pass: `test_upgrade_plan.py:86,94,101,120`. The tests cover a longer line (a whole-line match fails it), a marker on line 2 (reading only line 1 fails it), `.md`/`.sh`/`.py` migrations, line 5 vs line 6, under five lines, a lone CR, invalid UTF-8, and the `current` line never printed (`:176`).
3. pass: `test_upgrade_plan.py:158` holds another project's live lock, then makes `lock` fail and removes `code-repo`. It expects exit 0, empty stdout, and empty stderr each time.
4. pass: `:185`, `:194`, `:204`, `:219` (symlink compared by realpath), `:227`. The `:227` stub repo output differs from the git toplevel, and its holders print in status order.
5. pass: `:241` covers one or three arguments and no REPO.md. `:257` has 7 rows: state-version fails or is missing, code-repo fails or is missing, lock fails or is missing, and a non-JSON line. Each row checks the exact last stderr line (with the `upgrade-plan.py:` prefix and the callee's `.py` name), whether the callee's stderr passes through, and that no migration is listed. The model's `plan-no-repo-md` pins `state-version.py exited 2: no REPO.md in \S+`. See note 3 on the usage line.
6. pass: `:311` and `:323`. I checked the pinned values myself with a differential probe that ran the base `.sh` (from `git show origin/main:scripts/...`) and the tip `.py`. For `[1]`, the `.sh` exits 1 with empty stdout. For a holder followed by `null`, it exits 1 with stdout `held /p/x mode run phase a\n`. For a directory as a migration, it exits 0, lists the line unchanged, and keeps listing. The `.py` gives the same for all three.
7. pass: `UpgradePlanCase.setUp` (`:22`) copies only the `.py` callees and `plugin.py`. The stubs are written under `.py` names. `:297` shows a callee with only a `.sh` still resolves through `script_cmd`.
8. pass: the edits are listed in the implementer's report (pre-existing tests edited). The assertions are kept apart from the allowed edits: the `UpgradePlanAllowTest` rule form, the own-name prefix in messages, and the head-shim case replaced by `:101`/`:120`. The two folded tests' assertions are now stronger exact-line checks in `:257`. See note 1. `test_python_allow_rules_migration.py:374` switches to `.py`.
9. pass: the shebang is `#!/usr/bin/env python3` (file mode 100644). `setUp` makes the copies 0644 (`:31`), and `run_script` runs them with `sys.executable`. `:169`/`:176` get the model's listing.
10. pass: the docstring matches the base header word for word, with `.sh` changed to `.py`. Searching `commands/ references/ agents/ pipelines/ docs/ README.md` finds no `upgrade-plan.sh`. Both call sites use `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/upgrade-plan.py"` (manage.md:108) or name the script by `${CLAUDE_PLUGIN_ROOT}` path (upgrade.md:126). I read the rest of the Auto-upgrade and Fallback text in manage.md:100-141 and it is still true.
11. pass (partly unverified): `commands.lint` passes in full in the scratch, including shellcheck, `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK), and `migration-check.py`. Unverified: the full acceptance suite, which this gate does not run; the implementer records 134/134 modules. The missing-model check passes by reading: `upgrade-plan` is in `BASE_NAMES` and `models/upgrade-plan.json` exists.
12. pass: see Invariants.

## Invariants touched

- State upgrades are never skipped: holds. The `unattended: no` stop works the same way: the first five lines are split on `\n`, matched as a substring, and the loop breaks after `stop`. The differential probe matched the base on missing final newlines, CRLF, NUL bytes, invalid UTF-8, odd pending lines (no space, trailing space), empty pending output, and directories.
- Rules agree across agents: holds. The only prompt statements are manage.md:108,140 and upgrade.md:126, and all three name `.py`.
- Merging stays gated: holds; there is no `gh` call.
- Plugin paths stay portable: holds; both prompt references use `${CLAUDE_PLUGIN_ROOT}`.
- No owner answer is lost: not affected; there is no bot change and no bot caller.

## Port fidelity (correctness)

I traced each branch of `scripts/upgrade-plan.py` against the base `.sh`. Then I ran 13 differential scenarios, `.sh` at 979b61a against `.py` at the tip, comparing exit code and stdout:

- non-object status line, and a holder then `null`;
- a directory as a migration;
- state-version missing, and state-version killed by SIGTERM (143 = 128 - returncode matches bash's `$?`);
- state-version exiting 1 with empty output;
- odd pending lines;
- a blank status line (exits 2 after the holders printed before it);
- code-repo output with trailing whitespace and newlines (only newlines are stripped, both impls);
- a NUL byte in a migration head;
- no final newline, and CRLF;
- CR inside a status line;
- a project path with a trailing slash.

All 13 match, apart from the scratch path prefix. Only stderr differs: the `.sh` passed on `head` and bash warnings, which the `.py` cannot produce (note 4).

## Mutation record

`mutation-items.sh check` over origin/main with `ENG-294-implementer-3.md` (no earlier acceptance-test report, so no `--skip-hash`) exited 0 and printed no missing item and no stale hash. It printed only that `models/upgrade-plan.json` was skipped because it is not a test file. I read the claim rows for every added test name (`:101, :120, :158, :169, :219, :227, :257, :297, :311, :323`, model `:205`). Each claim has a row whose failing line is an assertion of that claim.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

1. `test_upgrade_plan.py:257` folds in the base test `test_failed_lock_status_is_an_error_not_a_clear_guard`, which dropped that test's control assertion `self.assertEqual(self.plan().returncode, 0)` before stubbing. The row's exact-message assertion (`:293`) already pins the cause of the exit 2, so the test still fails for the right reason. Strictly, the ticket's rule only allows the prefix and rule-form edits.
2. `test_upgrade_plan.py:158` first half: it never asserts that BOB's lock is live on the same repo (the GuardTest at `:185` shows the same setup trips the guard). The second half (lock fails and code-repo removed) catches a guard-first port either way.
3. Criterion 5 says every error's stderr "begins with the script's own `.py` name". The usage line is `usage: upgrade-plan.py ...` (Scope item 2 and the base), so it names the script without beginning with it. The model's `usage` transition pins the Scope form. Consider rewording the criterion in a later ticket of the same kind.
4. Stderr is not identical to the base. An unreadable listed migration, or an empty pending line, no longer prints `head: ...` errors, and a NUL byte no longer prints bash's "ignored null byte" warning. The header contract and criteria cover exit codes and stdout only.
5. `test_upgrade_plan.py:217-218`: two blank lines inside the `UpgradePlanGuardTest` class body before the added method (cosmetic).
6. `scripts/upgrade-plan.py:24` uses `from plugin import script_cmd` where siblings use `import plugin` (`scripts/discovery.py:32,162`). The ticket prescribes this form, so no finding.
7. The implementer report says "The `mutation-items.sh check` run is below." but includes no output. I ran it (see Mutation record) and it is clean.

## Out-of-scope findings

The implementer's two `[follow-up ENG-294]` backlog items stand, both base quirks the port keeps:

- a valid-JSON non-object status line crashes with exit 1;
- an unreadable migration is listed as runnable.

## Coverage

- Files reviewed: `scripts/upgrade-plan.py`, the deleted `scripts/upgrade-plan.sh`, `commands/manage.md`, `commands/upgrade.md`, `tests/acceptance/models/upgrade-plan.json`, `tests/acceptance/test_upgrade_plan_model.py`, `tests/acceptance/test_upgrade_plan.py`, and `tests/acceptance/test_python_allow_rules_migration.py`.
- Also read for context: `tests/acceptance/modelcheck.py` (ModelCase run), `test_state_version_model.py` (the sibling override), and `scripts/discovery.py` (a sibling's `script_cmd` use).
- REPO.md Review checklist: I applied Every diff and Scripts. Engine prompts applied to the two prompt edits (no new step, only the call form). Bot and Hook were not touched.
- Not reviewed by running: the full acceptance suite (gate rule).

## Verdict
verdict: APPROVE
tip: c4dc707f9485f8fcbd1453b4e82a5934e8e3a06f
