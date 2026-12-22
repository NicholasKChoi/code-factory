# ENG-280 implementer report

- Ticket: ENG-280 (Port merge.sh to merge.py), first pass (no Rework sections; Re-spec 1 applied: `test_python_allow_rules_migration.py` untouched)
- Branch: `eng-280-port-merge`, base `origin/main` f04bd5d8268c5ed5bad76cb76831b33077750831
- Tip: 424c6c12bc633b53244b2cce6e8624d2d71c6950 (one commit)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-280-port-merge
- Dependencies ENG-264, ENG-266, ENG-268, ENG-277 are all `integrated` and in the base.
- Prerequisites: python3, bash, git, shellcheck are all present. No runtime is declared, so there is no version mismatch.

## Files touched

- `scripts/merge.py` (new): the port. Its docstring is the `merge.sh` header with `merge.sh` changed to `merge.py`. It has the per-subcommand argument checks in `.sh` order, `os.execv` hand-off through `plugin.script_cmd` for qualify, open, and refresh, `decline` through `declines.decline_lines`, and `run` (prepare, base read, `baseBranch`, ready, pinned merge, clean).
- `scripts/merge.sh`: deleted.
- `tests/acceptance/models/merge.json` (new): a total model with `origin.commit` f04bd5d (the base). It has 12 states, 49 inputs, 49 transitions, and 11 `impossible` entries, and uses exits 0, 1, 2, 3, 4.
- `tests/acceptance/test_merge_model.py` (new): `MergeModel(ModelCase)` and `ModelOriginTest`.
- `scripts/automerge.py`, `scripts/refresh.py`: the `qualify`/`open` error lines, the refresh skip line, and the docstrings now name `merge.py`.
- `scripts/declines.py`, `scripts/gate.py`, `scripts/babysit.py`, `scripts/open-pr.py`: docstring and comment mentions only.
- `commands/manage.md`, `references/manage/prs.md`, `references/manage/merge.md`, `commands/init.md`, `commands/upgrade.md`: every call line is now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge.py" ...` and every prose mention says `merge.py`. The example rule in the Denied-call text is now `Bash(python3 <plugin root>/scripts/merge.py *)`.
- `tests/acceptance/test_merge.py`: `self.script` switched to `.py` in all four classes. Two tests added (listed below).
- `tests/acceptance/test_automerge.py`, `test_next.py`, `test_allow.py`, `test_checkout.py`: renamed to the `.py` script. `test_checkout.py` also gained `assertNotIn("merge.py", out)`.
- `tests/acceptance/test_gate.py`, `test_babysit.py`, `test_open_pr.py`: printed-command regexes changed from `bash \S+/merge\.sh` to `python3 \S+/merge\.py`.
- `tests/acceptance/test_plugin_callers.py`: helper `PrintedTest.plugin_with` (see Pre-existing tests edited).

## Tests run

- `test_merge_model`: 99 tests OK. That is 49 transitions × sh (base `merge.sh` from `origin.commit`) and py, plus the origin test. Before `merge.py` existed, all 49 sh transitions also passed on the live `merge.sh`.
- `test_merge test_automerge test_allow test_merge_message test_modelcheck`: 236 OK.
- `test_next test_load_budget test_allow_coverage test_gate test_babysit test_open_pr`: OK. This run first exposed the three printed-command regexes, which are now fixed: gate/babysit/open_pr 56 OK.
- `test-parallel.py` over test_batch, test_checks_evidence, test_pass_context, test_driver_handoff, test_fixture, test_pr, test_rebases, test_run_pass, test_plugin_callers, test_rework, test_next_model, test_reconcile, test_python_allow_rules_migration, test_retired_wrappers, test_stale_body, test_plugin, test_drive_end: 16/17 passed. `test_plugin_callers` failed, was fixed, and then passed on its own (3 OK).
- `test_checkout.InstallDocsTest`: 6 OK.
- `commands.unit` (`bot/tests`): 163 OK, 66 skipped (discord.py, a REPO.md Tooling gap).
- I did not run the whole acceptance suite here. A `test-parallel.py -j 8` attempt hit the 10-minute bound. The suite belongs to acceptance-test. I grepped the modules I did not run for references to the merge script and found none.
- What the tests encode:
  - Every argument error exits 2 with the reason line and usage lines naming the impl, makes no gh call, and writes no file. `is_idle` compares the gh log and every file of three project trees.
  - In `run`, ready comes before merge. No merge happens after a prepare, base-read, `baseBranch`, mismatch, or ready failure.
  - The merge call's exact argv (`--match-head-commit <pin>`, `--admin`, `--subject <title with quotes and $(...)>`, `--body-file`) is checked, along with the trailer with `$(...)` reaching the body file unchanged.
  - Clean runs after every post-prepare end and never after a prepare failure, and a failed clean adds `issue:` with the exit unchanged.
  - A failed merge makes one merge call and one head read.
  - The hand-off exits are 0/3/4 for qualify, 0/2 for open, and 0/1 for refresh.
  - The decline repeat rule and faked-head drop keep the base's behavior.
- Acceptance spec files: the model test and `test_merge.py` live in the harness dir. `commands.acceptanceSetup` is empty. The single-file commands were `PYTHONPATH=tests/acceptance python3 -m unittest test_merge_model` and `python3 -m unittest test_merge.MergeRunTest` (from `tests/acceptance`). Both pass.

## Pre-existing tests edited

- `test_merge.py` (all four classes, `self.script`), `test_automerge.py` (the qualify helper now runs `[sys.executable, ...merge.py]`; the decline, open, and usage helpers; the copied-scripts case; the CallChainTest docstring and test name `test_the_pin_merge_py_run_gets_...`), `test_next.py:770,776,802` and its docstring, `test_allow.py:116` (the loop name `merge.py`), `test_checkout.py:2087,2110` (the `python3 ... merge.py *` rule) and `:2102-2103` (the absence check, now also on `merge.py`). Only the script name changed, under Scope item 6.
- `test_gate.py:234`, `test_babysit.py:135`, `test_open_pr.py:80`: the regex now expects `python3 \S+/merge\.py`. Expected values are otherwise unchanged. Allowed by item 6's rule for any other test found naming the script.
- `test_plugin_callers.py:PrintedTest.plugin_with`: it assumed every callee still had a `.sh` in the plugin copy. It now leaves each callee only as its `.<form>` file and creates an empty one when the copy lacks it, so the `merge` rows' `sh` form still has a `merge.sh` to print. Assertions and rows are unchanged. Same item-6 rule.

## New tests added

- `test_merge.py:108 test_merge_failure_at_a_head_the_short_pin_abbreviates_adds_no_head_note`: pin `aaaaaaa`, head read gives the full PIN, so no `head moved` note.
- `test_merge.py:113 test_silent_prepare_and_clean_failures_name_merge_message_py`: a copied scripts dir with a stub `merge-message.py` that exits per `STUB_PREPARE`/`STUB_CLEAN` and prints nothing. It checks `merge-message.py prepare exited 5`, and `issue: merge-message.py clean failed` after both a merge and a ready decline.

## Doc claims

- The `scripts/merge.py` module docstring is the `merge.sh` header byte for byte except `merge.sh` → `merge.py`. It was generated from `git show origin/main:scripts/merge.sh` lines 2-111. The other scripts named in it (`stale-body.sh`, `ci-wait.sh`, `checks-evidence.sh`, `graph.py`, `merge-message.py`) are left as at the base.
- `merge.py` comments:
  - "POSIX [[:space:]] in the C locale; \s would also take Unicode spaces." (`REPO` regex: an explicit `[^/ \t\n\r\f\v]` class.)
  - "subcommand -> (argument counts after it, checker, index of <pr> or None, index of <project-dir>)" (`SUBCOMMANDS` tuple layout, read by `check_args`.)
  - "Exit 0 even when the run logs cannot be read: the header promises 0 in each case." (`decline`: it catches any exception from `declines.decline_lines`, prints the traceback, and returns 0, as `merge.sh`'s `python3 -c ...; exit 0` did.)
  - The stacked-child comment is copied from `merge.sh`.
- `merge.py` docstrings:
  - `first_line`: "The first line holding any character, as `sed -n '/./{p;q}'` prints it". It uses `text.split("\n")` and the first non-empty element.
  - `output`: trailing line breaks are dropped (`rstrip("\n")`), and the text is stdout or stderr per the discarded stream.
  - `gh_read`: "" on failure.
  - `gh_error`: stdout is discarded.
- `automerge.py`, `refresh.py`, `declines.py`, `gate.py`, `babysit.py`, `open-pr.py`: only `merge.sh` → `merge.py` inside existing sentences.
- `test_plugin_callers.py` `plugin_with` docstring: "A plugin copy in which each callee exists only as its `.<form>` file, an empty one when the copy lacks it." The loop body removes the other extension and creates the missing one.
- `test_merge_model.py` module docstring and `holds` docstring: these describe `FILES`, the STUB_* variables read by the stub in `write_stub`, and the `holds` checks (calls, kept body ending in the trailer, reports mode 0o500, checkpoint head).

## Pinned outputs

None. No criterion says to pin engine-returned values. The model's patterns are the base `merge.sh` outputs, and both impls produce them.

## Mutation checks

`at 424c6c12bc633b53244b2cce6e8624d2d71c6950 0c6f723b7e8cd305`

All breaks ran in the `mutate-ENG-280` scratch (`checkout.sh scratch ... mutate-ENG-280 eng-280-port-merge eng-280-port-merge`, created at 424c6c1). Each break was applied, the named test was run, the failing file:line recorded, and the file reset, with `git status --porcelain` asserted empty before the next. A script (`/tmp/implementer-ENG-280/mutate.py`) drove the runs.

Provisioning: none needed. The plugin is stdlib-only, there is no lockfile, and `commands.codegen` is empty. The scratch clone holds the history the `sh` impl needs.

`tree-record.py` on the task checkout:
- Before: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After removing the scratch: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- The two match.

| item | break | alternative / note | failing assertion |
|------|-------|--------------------|-------------------|
| tests/acceptance/test_automerge.py:498 | scripts/merge.py USAGE: `"usage: merge.py qualify` → `"usage: merge.sh qualify` | old name | tests/acceptance/test_automerge.py:498 |
| tests/acceptance/test_automerge.py:499 | scripts/merge.py USAGE: `"       merge.py open` → `merge.sh open` | old name | tests/acceptance/test_automerge.py:499 |
| tests/acceptance/test_automerge.py:535 | scripts/merge.py `Run.main`: `--match-head-commit self.pin` → `self.pin[:7]` | | tests/acceptance/test_automerge.py:547 |
| claim tests/acceptance/test_automerge.py:535 "the pin merge.py run gets is qualify's pin" | scripts/merge.py `--match-head-commit self.pin` → `self.pin[:7]` (merge.py passes another value than the qualified pin) | | tests/acceptance/test_automerge.py:547 |
| claim tests/acceptance/test_automerge.py:535 "from the live head" | scripts/automerge.py `first_unmet`: `pin_or_no_head(caller, ...)` → `pin_or_no_head('batch', ...)` | rejected alternative: the recorded head instead of the live head | tests/acceptance/test_automerge.py:541 |
| tests/acceptance/test_babysit.py:135 | scripts/plugin.py `printed`: interpreter word → always `"bash"` | | tests/acceptance/test_babysit.py:135 |
| tests/acceptance/test_checkout.py:2103 | scripts/allow.py `rule_set`: add `--with-merge` to the flags always | a merge rule written without the flag | tests/acceptance/test_checkout.py:2103 |
| tests/acceptance/test_checkout.py:2111 | scripts/allow.py `WITH_MERGE = (("merge", " *"),)` → `" run *"` | | tests/acceptance/test_checkout.py:2111 |
| tests/acceptance/test_gate.py:234 | scripts/plugin.py `printed`: interpreter word → always `"bash"` | | tests/acceptance/test_gate.py:234 |
| tests/acceptance/test_merge.py:108 | scripts/merge.py `if head and not head.startswith(self.pin):` → `if head and head != self.pin:` | rejected alternative: equality, not prefix | tests/acceptance/test_merge.py:111 |
| claim tests/acceptance/test_merge.py:108 "merge failure at a head the short pin abbreviates adds no head note" | the same break: `head != self.pin` | equality instead of prefix | tests/acceptance/test_merge.py:111 |
| tests/acceptance/test_merge.py:111 | the same break: `head != self.pin` | | tests/acceptance/test_merge.py:111 |
| tests/acceptance/test_merge.py:113 | scripts/merge.py `"merge-message.py prepare exited %d"` → `"merge-message.sh prepare exited %d"` | old name | tests/acceptance/test_merge.py:130 |
| claim tests/acceptance/test_merge.py:113 "silent prepare failure names merge-message.py" | scripts/merge.py prepare fallback → `merge-message.sh prepare exited %d` | old name | tests/acceptance/test_merge.py:130 |
| claim tests/acceptance/test_merge.py:113 "silent clean failure names merge-message.py" | scripts/merge.py clean fallback `"merge-message.py clean failed"` → `"merge-message.sh clean failed"` | old name | tests/acceptance/test_merge.py:130 |
| tests/acceptance/test_merge.py:126 | each of the three rows has its own break. Row 1: prepare fallback → `merge-message.sh`. Row 2: clean fallback → `merge-message.sh` (also fails row 3). Row 3: `Run.main` ready failure prints the decline and returns 3 with no clean | row 3: no clean after a ready decline | tests/acceptance/test_merge.py:130 (for rows 1, 2, 3 respectively) |
| tests/acceptance/test_merge.py:130 | scripts/merge.py clean fallback → `merge-message.sh clean failed` | | tests/acceptance/test_merge.py:130 |
| tests/acceptance/test_merge_model.py:268 | restore `scripts/merge.sh` from origin/main in the scratch | | tests/acceptance/test_merge_model.py:269 |
| claim tests/acceptance/test_merge_model.py:268 "the live merge.sh is gone" | restore `scripts/merge.sh` | | tests/acceptance/test_merge_model.py:269 |
| tests/acceptance/test_merge_model.py:269 | restore `scripts/merge.sh` | | tests/acceptance/test_merge_model.py:269 |
| tests/acceptance/test_open_pr.py:80 | scripts/open-pr.py `Ctx.printed`: interpreter word → always `"bash"` | | tests/acceptance/test_open_pr.py:80 |

Extra model breaks (the model's generated transitions are not listed items):
- `if self.admin == "true"` → `"false"`: `test_py_run_merged` fails on `is_merged`.
- Ready call skipped: `is_merged` fails.
- The merge passed through `bash -c "gh " + " ".join(args)` (the shell-string alternative): exit 3 instead of 0.

## Codegen, build, lint

- codegen and build: empty in REPO.md, not applicable.
- lint (`commands.lint`): exit 0. It covers `bash -n`, `py_compile`, shellcheck (installed, ran), `test_allow_coverage`, `test_load_budget`, and `migration-check.sh`.
- Every acceptance spec file I added or edited ran with its single-file command. None is blocked.

## Invariant check

- Merging stays gated: upheld. `merge.py run` is the only place that calls `gh pr ready`/`gh pr merge`, it is reached only through `run` with the arguments checked, and no other path was added. The `allow` merge rule is still written only under `--with-merge` (`test_checkout.py:2103`).
- Rules agree across agents: upheld. Every prompt and doc naming the script now says `merge.py`. A grep of `commands/ references/ agents/ pipelines/ docs/` for `merge.sh` finds nothing.
- Plugin paths stay portable: upheld. Every call line is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge.py"`.
- State upgrades: not touched. There is no REPO.md field or state format change.

## Unverified assumptions added

None beyond the ticket's. The `gh` behaviors stay faked by the stub `gh`. The silent `merge-message.py` stub in `test_merge.py` fakes a plugin script, not an external tool.

## Defects fixed in code this ticket adds or changes

None found beyond the test-helper update above.

## Out-of-scope findings

- A `merge.sh`/`merge.py` quirk the port keeps; it belongs in BACKLOG.md as a `[follow-up ENG-280]`, which I did not write to the state dir. `run` rejects only `\n` in a trailer, but `merge-message.py prepare` also rejects `\r` with a usage error (exit 2). So a trailer holding `\r` is not a `merge.py` usage error (exit 2). It becomes `declined #<pr> merge-failed: usage: merge-message.py prepare ...` (exit 3), with no clean. Evidence: `scripts/merge.py` `check_run` (`"\n" not in trailer`) against `scripts/merge-message.py` `main` (`"\n" in trailer or "\r" in trailer`).
- `merge.sh` (and so `merge.py`) runs gh with no timeout, so a hanging `gh pr ready`/`merge` blocks the caller. The port keeps this; it is not a regression.

## Verdict
verdict: needs_review
tip: 424c6c12bc633b53244b2cce6e8624d2d71c6950
