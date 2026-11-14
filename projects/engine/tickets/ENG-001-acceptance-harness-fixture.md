# ENG-001: Acceptance harness fixture with init-state and locate cases

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M1
- **Priority**: high
- **Risk**: standard
- **Invariants**: State upgrades are never skipped (adjacent: the tests pin `scripts/init-state.sh` behavior; the ticket does not change it, `templates/**`, or `migrations/**`); Merging stays gated (adjacent: `scripts/**`; the harness calls no `gh pr` command and stubs `gh`)
- **Unverified assumptions**: none
- **LOC estimate**: ~360 (tests and harness code only: `tests/acceptance/fixture.py` ~180, `test_init_state.py` and `test_locate.py` ~180 together; no business logic)
- **Depends on**: none
- **On merge**: REPO.md acceptanceHarness: "tests/acceptance/test_<script>.py: unittest cases on tests/acceptance/fixture.py (scratch code repo, bare origin, state clone in a temp dir) that run scripts and migrations as subprocesses"; REPO.md commands.acceptance: "python3 -m unittest discover -s tests/acceptance"; REPO.md commands.lint: append `tests/acceptance/*.py` to the `py_compile` list; REPO.md Review checklist, Scripts: replace "No design doc" with "Acceptance cases: `tests/acceptance/test_<script>.py`"
- **Source**: M1 criteria M1.1 and M1.2 (init-state, locate); design/M1.md sections "Harness: tests/acceptance/fixture.py", "Harness coverage (M1.2)", "REPO.md (state)"

## Context

Scripts under `scripts/` are checked by hand in a scratch repo today (CLAUDE.md), and `commands.acceptance` and `acceptanceHarness` in the state `REPO.md` are empty, so acceptance-test reports `SKIPPED` on every script ticket. This ticket builds the Python `unittest` harness the rest of M1 stands on: a fixture that makes a scratch code repo, bare origin, and state repo (a repo that `init-state.sh` may turn into a clone) in a temp dir and runs plugin scripts against it as subprocesses with an isolated environment, plus the first two script test files that prove the fixture works. Later M1 tickets (the `checkout.sh` and migration 005 tickets) wait for this one to be `integrated` so acceptance-test can write their tests.

## Scope

All new files; no script or migration changes. There is no `tests/` dir at the repo root today (checked at `origin/main`), and no `__init__.py` is added (`unittest discover -s tests/acceptance` imports `fixture` as a top-level module).

1. `tests/acceptance/fixture.py`: the contract in design/M1.md "Harness: `tests/acceptance/fixture.py`" and "Isolated env" and "Fixture world", with these names exactly: `PLUGIN_ROOT`, `Scratch` (`root`, `origin`, `code`, `factory`, `project`, `env`; `__init__(with_state=True)`, `run`, `git`, `commit`, `add_row`, `stub_gh`, `legacy_worktree`, `cleanup`), `ScratchCase` (`with_state` class attribute, `setUp`). Pointers for building it:
   - `root` holds `<root>/bin` (first on `PATH`, holding the `gh` stub), `<root>/tmp` (`TMPDIR`), `<root>/state` (`XDG_STATE_HOME`), and `<root>/gitconfig` (`GIT_CONFIG_GLOBAL`); the fixture creates each before any subprocess runs, in both `with_state` modes.
   - `factory` is made by running `scripts/init-state.sh` in `code`; `REPO.md` comes from `templates/REPO.md` with `baseBranch: main` and `worktreeRoot: worktrees`; `project` holds a copy of `templates/TASK-GRAPH.md` with no rows. `with_state=False` stops after `code`: `factory` and `project` keep their contracted paths but do not exist.
   - `add_row` wraps `scripts/graph.sh <project>/TASK-GRAPH.md add id=... col=...`. `add_row` and `legacy_worktree` need the state repo: on a `with_state=False` Scratch each raises an error saying the Scratch has no state, before running any subprocess, rather than failing inside `graph.sh` or `git`.
   - `stub_gh` rewrites `<root>/bin/gh` (default: exits 1, offline).
   - The isolation and stub tests observe the env through a plugin script, since `run` only runs `bash <path>` under `PLUGIN_ROOT`: `Scratch.run("scripts/run.sh", <dir>, "<command string>")` (run.sh `cd`s into `<dir>`, applies the state `REPO.md` `shellSetup`, then `bash -c`s the string). `run`'s contract does not change. `legacy_worktree` is defined here though only a later ticket's tests use it (design contract); keep it minimal and make it work (it is exercised by at least one test in this ticket, see criteria).
   - `run(env=...)`: a per-call `env` is merged over `Scratch.env`, never replacing it, so the PATH and gitconfig isolation always holds. `run` never inherits the owner's real state: the isolated env table is the whole rule (no network, no real repo, no `~/.local/state`, no `claude`).
2. `tests/acceptance/test_init_state.py` (`with_state = False`) covering the `scripts/init-state.sh` cases in design/M1.md "Harness coverage": new state dir, repeat run, origin has the state branch, local state branch only, state dir that is a worktree. The expected stdout prefixes and file contents are the ones in the `init-state.sh` header and body today. The worktree case makes the state dir's `.git` a file with `git worktree add` (not a hand-written `.git` file).
3. `tests/acceptance/test_locate.py` covering the `scripts/locate.sh` resolution order in its header. Every case except the inside-the-state-dir one uses `with_state=False`, because the legacy rule needs `<code>/.claude/code-factory/.git` absent. The inside-the-state-dir case uses `with_state=True`: `scripts/code-repo.sh` maps a path inside the state dir to the code repo only through the state repo's `code-factory.repo` config, and there the default has a `.git`, so both runs resolve to `<code>/.claude/code-factory`. The legacy dir is `<repo-parent>/<repo-name>-factory`, which is `<root>/code-factory` for the scratch `code` repo (one form used throughout), and needs a `.git` entry to count. The relative `stateDir` case writes `.claude/code-factory.json` into `code`.
4. `.gitignore`: add `__pycache__/` (the tests and `py_compile` write `tests/acceptance/__pycache__/`).
5. `CHANGELOG.md` `## Unreleased` entry for the harness.
6. Docs made untrue: `CLAUDE.md` bullet "Check a changed script with `bash -n`, then run it in a scratch repo under `$TMPDIR` before committing." stays true for scripts without a test, but should also name `commands.acceptance` for scripts that have one. State `REPO.md` edits are not part of the diff: they ship through `On merge`.

The implementer runs `python3 -m unittest discover -s tests/acceptance` once, since this ticket builds the harness (acceptance-test skips it), and records the result in its report. Review checks that record. No existing test (`bot/tests`) depends on anything this ticket changes; the search for `tests/` and `acceptance` in `bot/tests` found none.

**Out of scope:** `test_lock.py`, `test_graph.py`, `test_discovery.py` (later ticket), `test_checkout.py`, `test_task_clones_migration.py`, `checkout.sh`, any script or migration change, the REPO.md `exemplars` entry (moves to the ticket that adds `test_lock.py`), the real `commands.acceptance` run by acceptance-test, any new dependency.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `python3 -m unittest discover -s tests/acceptance` exits 0 from the repo root and runs both new test files; the implementer records the run in its report. (respec 2) A test asserts `Scratch.env` has `XDG_STATE_HOME`, `GIT_CONFIG_GLOBAL`, and `TMPDIR` under `root`, that `<root>/bin` is first on `PATH`, that `<root>/bin` and `<root>/tmp` exist in both `with_state` modes, and `GIT_CONFIG_NOSYSTEM=1`; and that `git config --global user.name` run via `Scratch.run("scripts/run.sh", ...)` prints the scratch gitconfig's name, not the owner's.
- [ ] A `Scratch()` has the contracted layout: bare `origin` whose `main` has one commit, `code` cloned from it with `origin` set, (respec 1) a `factory` that is a git repo on branch `code-factory-state` with `origin` set to the bare origin and `code-factory.repo` set to `code` (not a clone: origin has no state branch), a `project` whose `TASK-GRAPH.md` has no rows, and `REPO.md` in `factory` with `baseBranch: main` and `worktreeRoot: worktrees`. `Scratch(with_state=False)` stops after `code`. A test asserts both.
- [ ] `Scratch.env` is isolated: (respec 2) a test sets `CODE_FACTORY_DIR`, `CODE_FACTORY_LOCK_OWNER`, `CODE_FACTORY_DRIVE_PASS`, and `CODE_FACTORY_LOCK_LEASE` with `mock.patch.dict(os.environ)` before `Scratch()` is constructed (restored afterward), then shows `Scratch.run("scripts/locate.sh")` prints the default dir rather than the parent's `CODE_FACTORY_DIR`, and a command string printing the other three via `Scratch.run("scripts/run.sh", ...)` prints them empty; a per-call `env` passed to `run` is merged over `Scratch.env` (a test shows an added var is seen and `PATH` still starts with `<root>/bin`); `gh` run via `Scratch.run("scripts/run.sh", ...)` is the stub and exits 1 until `stub_gh` rewrites it (a test shows both the default exit and a stubbed stdout and exit code).
- [ ] `Scratch.cleanup` removes `root`, and `ScratchCase` registers it so a failing test still cleans up. `Scratch.run` returns a text-mode `CompletedProcess`, applies a 60 s timeout, defaults `cwd` to `code`, and with `check=True` raises on a nonzero exit.
- [ ] `Scratch.add_row` adds a row visible to `scripts/graph.sh ... get <id>`; `Scratch.legacy_worktree(branch)` returns a path under `<factory>/<worktreeRoot>/` whose `.git` is a file, and `legacy_worktree(None)` makes a detached one named `scratch-legacy`. A test pins each, so a later ticket can rely on them. (respec 2) On a `with_state=False` Scratch, `add_row` and `legacy_worktree` each raise, and afterward `factory` still does not exist (a test checks both, so a call that runs `git worktree add` or `graph.sh` before raising fails it).
- [ ] `test_init_state.py` cases fail when the script's behavior changes: a new state dir prints `created:`, has `.gitignore` containing `worktrees/`, and has `code-factory.repo` set to the code repo; a second run prints `exists:` and leaves the `.git/info/exclude` entry present exactly once; with the state branch on origin it prints `cloned:` and `from origin`; with the state branch only as a local branch it prints `from the local branch` and the clone's `origin` URL is the code repo's origin URL; with a state dir that is a worktree (`.git` is a file) it prints `worktree:` and exits 0.
- [ ] `test_locate.py` cases cover, each with a test that fails if the rule is reversed: `CODE_FACTORY_DIR` wins over every other source; `.claude/code-factory.json` `stateDir` relative resolves to `<code>/<stateDir>`; with neither, the default is `<code>/.claude/code-factory`; the legacy `<repo-parent>/<repo-name>-factory` dir is returned only when the default has no `.git`, and not when the default has one; (respec 2) on a `with_state=True` Scratch, running from inside the state dir resolves to the same dir as running from the repo root, `<code>/.claude/code-factory`; every other case runs on `with_state=False`.
- [ ] (respec 1) `.gitignore` ignores `__pycache__/`; `CLAUDE.md`'s script-check bullet names `commands.acceptance`.
- [ ] `CHANGELOG.md` has an entry under `## Unreleased` for the harness.
- [ ] The tests carry no ticket ids, invariant numbers, or milestone ids, and follow common.md Tests (cases that differ only in input are table rows; shared setup lives in the fixture).
- [ ] `bash -n` passes for every `scripts/*.sh` and `python3 -m py_compile tests/acceptance/*.py` passes (the lint command after `On merge` includes it).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-14

- Underspecified: factory layout (init, not clone), `run(env=)` merge, isolation observables, locate legacy setup, `__pycache__`.
- Changed: Scope and criteria state each; isolation criterion replaced with checkable env assertions.
- No branch work existed; nothing to keep.

## Re-spec 2 - 2026-11-14

- Underspecified: how env observables reach `run` (it only runs plugin scripts), the locate inside-state-dir case needing a state repo, adjacent invariants, the `<root>` subdirs, and `add_row`/`legacy_worktree` without state.
- Changed: observables go through `Scratch.run("scripts/run.sh", ...)`; locate cases split by `with_state`; Invariants lists two adjacent entries; Scope names the `<root>` layout and the no-state raise, with criteria for each.
- No branch work existed; nothing to keep.

## Rework 1 - 2026-11-14 (review)

Review passed tip 025c7562a47e8c59e327eb1782739dc0d55643be on 9 of 12 criteria; acceptance-test not yet run. Report: reports/ENG-001-review-1.md (the exact CHANGELOG replacement text is there).

### Findings

- `tests/acceptance/test_fixture.py:130-133`: the `add_row` test uses this ticket's real id and branch (`ENG-001`, `eng-001-x`); the criteria ban ticket ids in tests.
- `CHANGELOG.md` new entry: "no inherited `CODE_FACTORY_*`" claims more than the fixture does; it unsets only `CODE_FACTORY_DIR`, `CODE_FACTORY_LOCK_OWNER`, `CODE_FACTORY_DRIVE_PASS`, `CODE_FACTORY_LOCK_LEASE`.
- `tests/acceptance/test_fixture.py:35`: `assertNotEqual(LEAKED["CODE_FACTORY_DIR"], "")` compares a literal with a literal and can never fail.

### Required fixes

- [ ] Use `id="T-1"` and `branch="t-1-x"` in the `add_row` call and its `get`/`assertIn` lines.
- [ ] Replace the CHANGELOG entry with the review report's replacement text, which names the four unset variables.
- [ ] Delete the vacuous assertion at `test_fixture.py:35`; keep the real check at lines 36-40.
