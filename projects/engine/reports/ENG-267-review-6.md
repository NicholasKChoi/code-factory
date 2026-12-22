# ENG-267 review 6

- Branch `eng-267-allow-py`, tip `e2a4dc832a7f967c395330cfce457f6bb55033f1`. Base `origin/main` 7394354 (not stacked; equals the merge base and the model's `origin.commit`).
- This is the Rework 1 re-review by the gate that bounced fcd2b0b, done in full as the launch asked. Scratch `review-eng-267-allow-py`. Diff: `git diff origin/main...HEAD` (27 files). Delta since fcd2b0b: `git diff fcd2b0b..HEAD` (2 files, 2 lines).

## Required fixes from review 4

1. `tests/acceptance/test_allow.py:299`: **landed verbatim**. The line is `self.assertIn(f"Bash(bash {SCRIPTS}/lock.sh *)", allow[len(kept):])`.
   - Precondition: `scripts/lock.sh` exists at the tip and `lock.py` does not. `kept` holds no lock.sh rule.
   - ENG-267-implementer-5.md records the break `scripts/allow.py:111` -> `if False:` failing at 299, in both a claim row ("adds both forms (bash)") and an item row.
2. `scripts/allow.py:6-7`: **landed verbatim**. The docstring reads "The base group, always allowed, is the plugin's bookkeeping scripts in the BASE table below / and Read/Write/Edit inside the factory state dir. `--print` lists it."
   - Each fact survived: the group is always allowed; it holds the bookkeeping scripts plus the state-dir Read/Write/Edit; the scripts are the BASE table; `--print` lists it.
   - It holds against the code: `BASE` at :55-67, the state-dir rules at `rule_set` :118, and `--print` at :184-186.

The delta touches nothing else.

## Blocking findings

None.

## Acceptance criteria

1. Counterparts per flag set, a bash rule tied to its `.sh`, no `run.py`: **pass**.
   - `test_allow.py:244-252` maps the archived `allow.sh --print` at `origin.commit` to its counterparts for all five flag sets. It checks the set is exact and that no rule names `/run.py`.
   - `test_allow.py:254-266` runs a temp scripts dir (copies of `allow.py` and `plugin.py`, plus a stub `locate.py`). Adding `graph.sh` between the two runs adds exactly the bash rule.
2. Pinned shapes in both interpreters: **pass**.
   - `test_allow_coverage.py:218-228` asserts the whole `Rule` lists for serve, question-bot, and locate, in both python3 and bash.
   - `serve restart` and `question-bot stop` are still problems (`test_allow_coverage.py:197-216`).
3. Merge: **pass**.
   - `test_allow.py:287-308` checks that keys and entries are kept, that both forms are added (the python3 one at 298 and now the bash one at 299), that a rerun adds 0 and is byte-identical, and that no `.tmp` is left.
   - `AllowPrintTest` covers `--print` and `--user`.
4. `--with-network`, wrong types, unknown flag, invalid JSON, non-git repo: **pass**.
   - `AllowNetworkTest` covers the null and string row for each key path.
   - `test_allow.py:316-350` covers the rest.
5. Symlink invocation path: **pass** (`test_allow.py:268-278`). The code uses `abspath`, not `realpath`, at `allow.py:47`.
6. `locate` through the resolver: **pass** (`test_allow.py:366-387`). It covers py only and sh only, cwd equal to repo-dir, and a failing locate passing its code through with nothing written.
7. Model: **pass** by reading.
   - `models/allow.json`: `exits` is [0,1,2] and each is used. `origin.commit` is 7394354, which equals `origin/main`. The builder fixes the added count.
   - `test_allow_model.py:104` asserts `scripts/allow.sh` is gone.
   - I ran no model test (review runs none).
8. Migrations 001 and 005 resolve at run time: **pass**.
   - `test_state_clone_migration.py` and `MigrationResolverTest` cover py only, sh only, and both, plus a failing `.py` with no `.sh` fallback.
   - In 005, convert's exit 3 is kept and the `cleanup:` line names `python3 '<scripts>/allow.py'`.
   - Both migrations use an if/else `resolve`.
9. Drive-loop stop line: **pass** (`drive-loop.sh:833`; `test_drive_loop.py:997-999`).
10. `EXEMPT` keyed `allow.py` and `init-state.sh`, no stale entry, every prompt call allowed: **pass**. I ran `test_allow_coverage.py` inside `commands.lint`: 20 OK.
11. No `allow.sh` under commands/, agents/, pipelines/, references/, docs/, or README.md: **pass**.
    - A grep finds no hit. The only hits elsewhere are the model origin, tests that assert the file is absent, and the `ticket-lint.py` example the ticket keeps.
    - The Denied-call (manage.md) and Permissions-check (upgrade.md) definitions match `script_rules`.
12. Tests switched with assertions kept: **pass**. The only text changes are the ones the criterion allows. The one assertion this rework adds is the one review 4 dictated.
13. `test_load_budget.py`, `test_allow_coverage.py`, `commands.lint`: **pass**. I ran them at the tip and got LINT-OK, with shellcheck present. The full acceptance suite is **unverified** by me, since review runs none. The implementer's last full run was 100/100 at 327ce3b, and the later commits touch only test files and one docstring.
14. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: **holds**. manage.md Denied call and upgrade.md Permissions check state the same two-form rule; init.md, common.md, and retro.md only rename.
- State upgrades are never skipped: **holds**. No state format, field, or layout changes, and migration-check passes.
- Merging stays gated: **holds**. `allow.py` runs only `git rev-parse` and `locate`.
- Plugin paths stay portable: **holds**. Prompts use `${CLAUDE_PLUGIN_ROOT}/scripts/allow.py`.

## Mutation record

- `mutation-items.sh check` over origin/main, with ENG-267-implementer-3.md and ENG-267-implementer-5.md, exits clean: no missing items and a current hash. It printed only `skipped tests/acceptance/models/allow.json: unrecognized test file kind`.
- Claim rows read: every name claim has a row whose failing assertion checks that claim. The "adds both forms" claim now has separate python3 (298) and bash (299) rows.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

These carry over from review 4, unchanged:
- `allow.py:52,101`: the new `TIMEOUT = 60` turns a hang into a `TimeoutExpired` traceback.
- `allow.py:182`: when there is no `locate` at all, the run ends in a `FileNotFoundError` traceback. It still exits non-zero and writes nothing.
- `mutation-items.sh` does not recognize model files. That is a checker tooling gap.
- `migrations/001-state-clone.sh` has two pre-existing problems:
  - `cd "$(...)"` does not stop under `set -e` when code-repo fails;
  - `scripts` is relative when the migration is invoked by a relative path.

## Coverage

- Read in full at the tip:
  - code: `scripts/allow.py` (against the base `allow.sh`), the `plugin.py` resolver, the 001 and 005 migration diffs, and the drive-loop diff;
  - prompts and docs: every prompt and doc diff;
  - tests: the `test_allow.py`, `test_allow_coverage.py`, and `test_task_clones_migration.py` diffs, and `test_state_clone_migration.py`.
- `test_allow_model.py`, `models/allow.json`, and the one-line path switches in the other test files are unchanged since review 4, which read them in full.
- Checked against the ticket, the REPO.md Review checklist (Every diff, Engine prompts, Scripts), and review 4's findings.
- Ran `commands.lint` and `mutation-items.sh check`.
- Not run: the acceptance suite and the model test. No LSP tool was available.

## Verdict
verdict: APPROVE
tip: e2a4dc832a7f967c395330cfce457f6bb55033f1
