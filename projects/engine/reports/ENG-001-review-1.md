# ENG-001 review 1

- Branch eng-001-acceptance-harness-fixture, tip 025c7562a47e8c59e327eb1782739dc0d55643be, base main (d0b15a2). Full review (not delta).
- **Verdict: REQUEST CHANGES**

## Blocking findings

1. `tests/acceptance/test_fixture.py:130-133` - contract - The test uses this project's real ticket id and branch: `add_row(id="ENG-001", ..., branch="eng-001-x", ...)`, `get "ENG-001"`, `assertIn("branch=eng-001-x", ...)`. The criterion "The tests carry no ticket ids, invariant numbers, or milestone ids" fails, and so does common.md Shipped-artifact hygiene. - Shipped test code would carry a factory ticket id. - Direction: use a neutral id everywhere in that test: `add_row(id="T-1", title="t", branch="t-1-x", status="in_progress")`, `get`, `"T-1"`, `assertIn("branch=t-1-x", out)`. `graph.sh add` accepts any id with no `|` or newline, so the test still passes.

2. `CHANGELOG.md:5-9` (added entry) - contract (text) - "no inherited `CODE_FACTORY_*`" claims more than the code does. `fixture.py:14-19,37-38` removes only `CODE_FACTORY_DIR`, `CODE_FACTORY_LOCK_OWNER`, `CODE_FACTORY_DRIVE_PASS` and `CODE_FACTORY_LOCK_LEASE` (the design's table). Other variables the scripts read, such as `CODE_FACTORY_DRIVE_MAX`, `CODE_FACTORY_DRIVE_MODEL`, `CODE_FACTORY_SERVE_DIR` and `CODE_FACTORY_DISCORD_ENV`, are still inherited from `os.environ`. - The doc says more than the code does. - Replace the entry with exactly:
   ```
   - `tests/acceptance/` holds a `unittest` harness: `fixture.py` builds a scratch code repo, bare
     origin, and state repo in a temp dir and runs plugin scripts against them with an isolated
     environment (stub `gh`, private git config, and `CODE_FACTORY_DIR`, `CODE_FACTORY_LOCK_OWNER`,
     `CODE_FACTORY_DRIVE_PASS` and `CODE_FACTORY_LOCK_LEASE` unset). `test_init_state.py` and
     `test_locate.py` are its first cases; run them with
     `python3 -m unittest discover -s tests/acceptance`.
   ```
   Facts kept: tests/acceptance holds a unittest harness; fixture.py builds a scratch code repo, bare origin and state repo in a temp dir; it runs plugin scripts with an isolated env; stub gh; private git config; the first case files are test_init_state.py and test_locate.py; the run command. The one fact changed is "no inherited `CODE_FACTORY_*`", which was the defect.

3. `tests/acceptance/test_fixture.py:35` - test - `self.assertNotEqual(LEAKED["CODE_FACTORY_DIR"], "")` checks a module literal against a literal. No production change can make it fail, and common.md Tests says "No assertions that restate a literal". The ticket criterion requires following common.md Tests. - The line is dead weight that looks like a precondition but checks nothing. - Direction: delete the line. The test's real check is already lines 36-40: with the pop at `fixture.py:37-38` removed, `locate.sh` prints `/leaked/dir` (the value before) instead of `<code>/.claude/code-factory` (after), so the test fails on that mutation.

## Spec gaps

None.

## Acceptance criteria

| # | criterion | verdict | evidence |
|---|-----------|---------|----------|
| 1 | discover exits 0, runs both files; env assertions; scratch git name via run.sh | pass | The implementer records "Ran 28, OK (exit 0)". Review did not rerun it (harness-building ticket; the record is the check). `test_env_points_under_root` (XDG_STATE_HOME, GIT_CONFIG_GLOBAL and TMPDIR under root; bin first on PATH; GIT_CONFIG_NOSYSTEM=1), `test_bin_and_tmp_exist_in_both_modes`, and `test_global_git_name_is_the_scratch_one` (through `scripts/run.sh`). |
| 2 | Contracted layout; with_state=False stops after code | pass | `test_with_state_layout` checks origin main has 1 commit, the code origin URL, the factory branch `code-factory-state`, the factory origin, `code-factory.repo`, that origin has no state branch, REPO.md baseBranch/worktreeRoot, and no graph rows. `test_without_state_stops_after_code`. |
| 3 | Env isolation, per-call env merge, gh stub | pass | `test_parent_factory_vars_do_not_leak` (mock.patch.dict before construction; locate prints the default; the three others print empty through run.sh), `test_per_call_env_is_merged_over_scratch_env`, `test_gh_is_a_stub_until_rewritten` (exit 1, then `42`/3). The literal assertion at :35 is finding 3. |
| 4 | cleanup, ScratchCase registration, run text/timeout/cwd/check | pass | `fixture.py:106-107,139-141,56-64`; `test_cleanup_removes_root`, `test_run_is_text_mode_in_code_by_default`, `test_run_applies_a_timeout` (patches `fixture.TIMEOUT`, which `run` reads at call time; run.sh `exec`s, so the kill reaches `sleep`), `test_check_raises_on_nonzero_exit`. The addCleanup registration is checked by reading the code; no test covers it, and the criterion does not ask for one. |
| 5 | add_row / legacy_worktree pinned; raise without state | fail | Behavior passes (`StateHelpersTest`, `test_state_helpers_raise_without_state_before_running_anything` with subprocess.run mocked, plus a check that factory is absent). The add_row test carries a ticket id (finding 1). |
| 6 | test_init_state cases | pass | All five cases in `test_init_state.py:16-55`. Each fails on reversal, as the implementer's mutation runs recorded and the script reading confirms: the guard at init-state.sh:20, set-url at :41, the `-f .git` branch at :22. |
| 7 | test_locate cases | pass | `test_locate.py:91-118`. Env wins with config and the default `.git` both present. The relative join is checked. Legacy appears both with and without the default `.git`. The inside-state-dir case uses with_state=True and would resolve to `<factory>/.claude/code-factory` without `code-factory.repo`. |
| 8 | .gitignore `__pycache__/`; CLAUDE.md names commands.acceptance | pass | diff. The CLAUDE.md sentence becomes true when `On merge` sets `commands.acceptance`. |
| 9 | CHANGELOG Unreleased entry | fail | The entry exists, but it overstates the env isolation (finding 2). |
| 10 | No ticket/invariant/milestone ids; common.md Tests | fail | Findings 1 and 3. |
| 11 | bash -n and py_compile incl. tests/acceptance | pass | Review ran the lint command plus `tests/acceptance/*.py`: clean. |
| 12 | No INVARIANTS.md regressions | pass | See below. |

## Invariants touched

- Rules agree across agents: not touched (no agents/commands/pipelines/references change). Holds.
- State upgrades are never skipped: no change to templates/, migrations/, or the state scripts; the REPO.md edits ship through `On merge`. Holds.
- Merging stays gated: no scripts/ change. The only `gh` call in tests is `gh pr list` against the stub on `<root>/bin`. Holds.
- No owner answer is lost, Plugin paths stay portable: paths not touched. Hold.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- `test_locate.py:103-110`: the two legacy tests are one rule with two inputs, and could be a single `subTest` table. There are only two blocks, below the three-block threshold.
- `fixture.py:36`: `Scratch.env` starts from `os.environ`, so a run under a git hook would inherit `GIT_DIR`, `GIT_INDEX_FILE` or `GIT_WORK_TREE` and could point scratch git commands at the real repo. The design's env table does not list them, so this is a future hardening item, not a contract miss.
- `fixture.py:123`: the `baseBranch` substitution drops the template line's trailing comment, if it has one. Today the template line has none, so this is harmless.
- `tests/acceptance/test_fixture.py` is not in the ticket's file list. It carries the harness criteria that say "a test asserts", which is reasonable.

## Out of scope

- The implementer's report says its mutation runs left 56 `cf-acceptance-*` dirs in `/tmp`, made before the construction-failure cleanup fix. They need a manual cleanup.
- `graph.sh list` with no column arguments exits 1 ("unknown column:"), per the implementer's note. Possible graph.sh usability bug.

## Coverage

- Reviewed: all 7 changed files (`.gitignore`, `CHANGELOG.md`, `CLAUDE.md`, `tests/acceptance/{fixture,test_fixture,test_init_state,test_locate}.py`) against design/M1.md (Harness, Isolated env, Harness coverage, REPO.md), `scripts/init-state.sh`, `scripts/locate.sh`, `scripts/run.sh`, `scripts/graph.sh`, and the exemplar `bot/tests/test_board.py`.
- Lint: the commands.lint suite plus py_compile on tests/acceptance; clean.
- Not run: `commands.acceptance` / the harness (review checks the implementer's record instead).
- UI inspection: not applicable (`commands.preview` empty; no UI).
- REVIEW.md: not present. LESSONS.md: no entries.
- REPO.md Review checklist: Every diff applied (no REPO.md field change in the diff; the CHANGELOG entry is present). No section's `Paths:` covers `tests/**`.
