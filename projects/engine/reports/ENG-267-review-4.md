# ENG-267 review 4

- Branch `eng-267-allow-py`, tip `fcd2b0b90e70872e2aecc4f98a9d754a24c13e29`. Base `origin/main` 7394354 (not stacked; first review, full diff).
- Scratch `review-eng-267-allow-py`. Diff: `git diff origin/main...HEAD` (27 files).

## Blocking findings

1. `tests/acceptance/test_allow.py:287` - test - The name `test_merge_keeps_existing_entries_adds_both_forms_and_a_rerun_is_byte_identical` claims the merge adds both forms. The claim row for "adds both forms" in ENG-267-implementer-3.md points at `test_allow.py:298`, which checks only the `python3` form (`Bash(python3 {SCRIPTS}/graph.py *)`). No assertion in the test checks that a `bash` rule is added. The only `bash` rule in the test, `graph.sh`, is pre-seeded in `kept`. Trace: break `scripts/allow.py:111-112` so that no `bash` rule is ever emitted (`if os.path.isfile(...)` -> `if False:`). The test still passes. 296 and 297 hold because `kept` is unchanged. 298 holds because the python3 rule is still added. 299 and 300 are computed from `allow` itself. 304, 306, and 307 hold too. So the name claims a check its assertions do not make. Another test catching the same break does not excuse it. - Direction: after line 298, add `self.assertIn(f"Bash(bash {SCRIPTS}/lock.sh *)", allow[len(kept):])`.
   - It fails on `scripts/allow.py:111` changed to `if False:`, which emits no bash rules.
   - Precondition: `scripts/lock.sh` exists at the tip, and `kept` holds no `lock.sh` rule.
   - Value: absent from `allow` before the run, present after it.
   - Record a claim row for "adds both forms" that points at the new line. The alternative is to rename the test so it stops claiming both forms, but the criterion ("the python3 rules are added beside the `.sh` rules") reads best with the assertion added.

2. `scripts/allow.py:6-7` - contract (text) - The docstring says "The base group, always allowed, is the BASE table below: the plugin's bookkeeping scripts and Read/Write/Edit inside the factory state dir." The `BASE` table (`allow.py:55-67`) holds only script names. The Read/Write/Edit rules are added separately in `rule_set` (`allow.py:118`). The base header was accurate: its `rules=(...)` array did hold the three state-dir rules. The edit made it untrue. - Direction: replace the two docstring lines with exactly:
   ```
     The base group, always allowed, is the plugin's bookkeeping scripts in the BASE table below
     and Read/Write/Edit inside the factory state dir. `--print` lists it.
   ```
   Facts kept:
   - the base group is always allowed;
   - it is the plugin's bookkeeping scripts plus Read/Write/Edit inside the factory state dir;
   - the scripts are the BASE table below;
   - `--print` lists it.

## Acceptance criteria

1. Counterparts per flag set, a bash rule tied to its `.sh`, no `run.py`: **pass**.
   - `test_allow.py:244-252` compares, for each of the five flag sets, the archived `allow.sh --print` at `origin.commit` mapped to its counterparts against `allow.py --print`, exact set and nothing extra. It asserts no `/run.py`.
   - `test_allow.py:254-266` uses a temp scripts dir (copies of `allow.py` and `plugin.py`, plus a stub `locate.py`), adds `graph.sh` between two runs, and checks the difference is exactly the bash rule.
   - The ticket says "adds and removes"; the test adds only. The two runs still cover both states.
2. Pinned shapes in both interpreters: **pass**. `test_allow_coverage.py:218-228` asserts the exact `Rule` lists for serve (status and stop, plus start only with `--with-run`), question-bot (start), and locate (bare), in both python3 and bash. `serve restart` and `question-bot stop` are still problems (`test_allow_coverage.py:197-216`, run against `allow.py` rules).
3. Merge: **pass** on behavior (`test_allow.py:287-307`, plus `AllowPrintTest` for `--print` and `--user`). The test's name over-claims (finding 1).
4. `--with-network`, wrong types, unknown flag, invalid JSON, non-git repo: **pass**.
   - `AllowNetworkTest` covers the null and string rows for each key path, a byte-identical file, and no `.tmp`.
   - `test_allow.py:315-348` covers exit 1 with no stdout, exit 2 with the exact stderr (with `--print` too), and the invalid-JSON and non-git cases.
5. Symlink invocation path: **pass** (`test_allow.py:268-278`, both the archived sh and the py through symlinks; `SCRIPTS` uses `abspath`).
6. `locate` through the resolver: **pass**. `test_allow.py:365-386` covers py only, sh only, cwd equal to repo-dir, the state-dir rules, and a failing locate passing its code through with nothing written.
7. Model: **pass** by reading.
   - `models/allow.json` is total: 4 states x 4 inputs, with 8 rows plus 2 wildcard rows. `exits` is [0,1,2] and each exit is used.
   - `origin.commit` is 7394354, which equals `origin/main` (the PR base).
   - The builder fixes the added count at 3 (union of both `--print` outputs, minus the state-dir rules).
   - Patterns use `\S+/` and no literal root.
   - `test_allow_model.py:103` asserts `scripts/allow.sh` is gone.
   - The implementer ran the model on both impls; I ran no acceptance test.
8. Migrations 001 and 005 resolve at run time: **pass**.
   - `test_state_clone_migration.py` covers py only, sh only, and both; a failing `.py` stops 001 with code 5 and no `.sh` runs.
   - `MigrationResolverTest` covers the same three cases for 005. A failing `allow.py` gives a `cleanup:` line naming `python3 '<scripts>/allow.py'`, convert still runs, and its exit 3 is kept.
   - The opt-in comes from a `lock.sh` rule, and `--with-run` from a `run.sh` rule. The existing `Migration` tests cover the `graph.sh` opt-in.
   - Both scripts use an if/else resolver with `[[ -f ]]`.
9. Drive-loop stop line: **pass** (`drive-loop.sh:833`; `test_drive_loop.py:997-999`).
10. `EXEMPT` keyed `allow.py` and `init-state.sh`, no stale entry, every prompt call allowed: **pass**. I ran `test_allow_coverage.py` as part of `commands.lint`: 20 OK, including `test_exempt_entries_are_not_stale` and `test_every_prompt_call_is_allowed_or_exempt`.
11. No `allow.sh` in commands/, agents/, pipelines/, references/, docs/, or README.md: **pass**. A grep finds none. The Denied-call (manage.md:55-62) and Permissions-check (upgrade.md:33-40) definitions now state the checked or denied call's form, and that `allow.py` writes a python3 rule per script and a bash rule while the `.sh` exists, which matches `script_rules`.
12. Tests switched to `allow.py` with assertions kept: **pass**. The implementer's list matches the diff. The only text changes are the unknown-flag text, the 005 `cleanup:` text and its failure setup (a `.tmp` directory instead of a `python3` PATH stub), and the drive-loop stop text.
13. `test_load_budget.py`, `test_allow_coverage.py`, `commands.lint`, full suite: **pass** for lint, load budget, and coverage, which I ran (LINT-OK). The full suite is **unverified** by me, since review runs no acceptance suite. The implementer's record has 100/100 modules at 327ce3b, and the later commits touch only `test_allow.py`, `test_allow_coverage.py`, and `test_allow_model.py`, which it re-ran at the tip.
14. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: holds.
  - manage.md Denied call and upgrade.md Permissions check state the same two-form rule.
  - init.md, common.md, and retro.md only rename.
  - The call-shape statements in common.md:63 and manage.md:38 agree.
- State upgrades are never skipped: holds. No REPO.md field, state format, or layout changes. 001 and 005 change only their calls, and migration-check passes.
- Merging stays gated: holds. `allow.py` runs only `git rev-parse` and `locate`.
- Plugin paths stay portable: holds. Prompts use `${CLAUDE_PLUGIN_ROOT}/scripts/allow.py`.

## Mutation record

- `mutation-items.sh check` over origin/main with ENG-267-implementer-3.md exits 0, with no missing items and a current hash. It printed `skipped tests/acceptance/models/allow.json: unrecognized test file kind` (see notes).
- Claim rows read: each name claim has a row. The "adds both forms" row's failing assertion does not check the bash half (finding 1).
- The other rows I read check their claims. Examples:
  - 252 fails on an extra `Glob` rule;
  - 278 fails on `realpath`;
  - 93 and 95 fail on `&& ||` and on a retry with the `.sh`;
  - 845 and 847 fail on the base cleanup text and on an sh fallback.

## Bot reconciliation

No `reviewBot` block in REPO.md; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- `scripts/allow.py:52,101`: `TIMEOUT = 60` is new. The base ran `git rev-parse` and `locate` with no timeout. A hang now raises an uncaught `subprocess.TimeoutExpired` traceback (exit 1) instead of waiting. This matches sibling scripts (`ticket-deps.py:28`, `link.py:62`) and only bites on a hang.
- `scripts/allow.py:182`: when neither `locate.py` nor `locate.sh` exists, `plugin.script_cmd` raises `FileNotFoundError` and the run ends with a traceback (non-zero, nothing written). That still meets the contract, though the message is not clean.
- `tests/acceptance/models/allow.json`: `mutation-items.sh` does not recognize model files, so the model's rows have no item rows or breaks in the record. By reading, each row pins a stdout, stderr, or state that a realistic break moves. For example, no dedupe changes `granted-plain`'s `added 0`, and type-checking without `--with-network` turns `bad-sandbox-plain` into exit 1. This is a tooling gap in the checker, not this ticket's to fix.
- `test_allow.py:315` partly overlaps `AllowNetworkTest.test_wrong_typed_sandbox_value_exits_and_leaves_the_file_alone`. The new test pins exit 1 and empty stdout where the old one asserts only non-zero. It could have been folded into that table.
- Pre-existing, out of scope (the implementer also found them), in `migrations/001-state-clone.sh`:
  - `cd "$(code-repo ...)"` does not stop under `set -e` when code-repo fails;
  - `scripts` is relative when the migration is invoked by a relative path.

## Coverage

- Read in full:
  - code: `scripts/allow.py` (against the base `allow.sh`), `scripts/plugin.py`, `migrations/001-state-clone.sh`, `migrations/005-task-clones.sh`, the `drive-loop.sh` diff;
  - prompts and docs: the commands/init.md, manage.md, upgrade.md, agents/retro.md, references/common.md, and docs/guide.md diffs and their surrounding sections;
  - tests: `models/allow.json`, `test_allow_model.py`, `test_state_clone_migration.py`, and the `test_allow.py`, `test_allow_coverage.py`, `test_task_clones_migration.py`, and `test_drive_loop.py` diffs; the one-line path switches in the other nine test files.
- Checked against `design/M7.md` Allow rules and Frozen migrations, the ticket, LESSONS.md, the REPO.md Review checklist (Every diff, Engine prompts, Scripts), and spec-checklist.md.
- Grepped for every caller and statement of `allow.sh`/`allow.py`.
- Ran `commands.lint`, which passed.
- Not run: the acceptance suite and the model test (review runs none). No LSP tool was available.

## Required fixes

- [ ] tests/acceptance/test_allow.py:298 - After this line add `self.assertIn(f"Bash(bash {SCRIPTS}/lock.sh *)", allow[len(kept):])`, so the "adds both forms" name claim has an assertion for the bash form. It must fail when `scripts/allow.py:111` becomes `if False:` (no bash rule emitted). Precondition: `scripts/lock.sh` exists and `kept` holds no lock.sh rule; the rule is absent before the run and present after. Add the claim row to the mutation record pointing at the new line.
- [ ] scripts/allow.py:6 - (text) Replace docstring lines 6-7 with exactly:
  ```
    The base group, always allowed, is the plugin's bookkeeping scripts in the BASE table below
    and Read/Write/Edit inside the factory state dir. `--print` lists it.
  ```

## Verdict
verdict: REQUEST_CHANGES
tip: fcd2b0b90e70872e2aecc4f98a9d754a24c13e29
text-only: no
