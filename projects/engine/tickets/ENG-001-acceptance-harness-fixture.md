# ENG-001: Acceptance harness fixture with init-state and locate cases

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M1
- **Priority**: high
- **Risk**: standard
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: ~360 (tests and harness code only: `tests/acceptance/fixture.py` ~180, `test_init_state.py` and `test_locate.py` ~180 together; no business logic)
- **Depends on**: none
- **On merge**: REPO.md acceptanceHarness: "tests/acceptance/test_<script>.py: unittest cases on tests/acceptance/fixture.py (scratch code repo, bare origin, state clone in a temp dir) that run scripts and migrations as subprocesses"; REPO.md commands.acceptance: "python3 -m unittest discover -s tests/acceptance"; REPO.md commands.lint: append `tests/acceptance/*.py` to the `py_compile` list; REPO.md Review checklist, Scripts: replace "No design doc" with "Acceptance cases: `tests/acceptance/test_<script>.py`"
- **Source**: M1 criteria M1.1 and M1.2 (init-state, locate); design/M1.md sections "Harness: tests/acceptance/fixture.py", "Harness coverage (M1.2)", "REPO.md (state)"

## Context

Scripts under `scripts/` are checked by hand in a scratch repo today (CLAUDE.md), and `commands.acceptance` and `acceptanceHarness` in the state `REPO.md` are empty, so acceptance-test reports `SKIPPED` on every script ticket. This ticket builds the Python `unittest` harness the rest of M1 stands on: a fixture that makes a scratch code repo, bare origin, and state clone in a temp dir and runs plugin scripts against it as subprocesses with an isolated environment, plus the first two script test files that prove the fixture works. Later M1 tickets (the `checkout.sh` and migration 005 tickets) wait for this one to be `integrated` so acceptance-test can write their tests.

## Scope

All new files; no script or migration changes. There is no `tests/` dir at the repo root today (checked at `origin/main`), and no `__init__.py` is added (`unittest discover -s tests/acceptance` imports `fixture` as a top-level module).

1. `tests/acceptance/fixture.py`: the contract in design/M1.md "Harness: `tests/acceptance/fixture.py`" and "Isolated env" and "Fixture world", with these names exactly: `PLUGIN_ROOT`, `Scratch` (`root`, `origin`, `code`, `factory`, `project`, `env`; `__init__(with_state=True)`, `run`, `git`, `commit`, `add_row`, `stub_gh`, `legacy_worktree`, `cleanup`), `ScratchCase` (`with_state` class attribute, `setUp`). Pointers for building it:
   - `factory` is made by running `scripts/init-state.sh` in `code`; `REPO.md` comes from `templates/REPO.md` with `baseBranch: main` and `worktreeRoot: worktrees`; `project` holds a copy of `templates/TASK-GRAPH.md` with no rows. `with_state=False` stops after `code`.
   - `add_row` wraps `scripts/graph.sh <project>/TASK-GRAPH.md add id=... col=...`.
   - `stub_gh` rewrites `<root>/bin/gh` (default: exits 1, offline). `legacy_worktree` is defined here though only a later ticket's tests use it (design contract); keep it minimal and make it work (it is exercised by at least one test in this ticket, see criteria).
   - `run` never inherits the owner's real state: the isolated env table is the whole rule (no network, no real repo, no `~/.local/state`, no `claude`).
2. `tests/acceptance/test_init_state.py` (`with_state = False`) covering the `scripts/init-state.sh` cases in design/M1.md "Harness coverage": new state dir, repeat run, origin has the state branch, local state branch only, state dir that is a worktree. The expected stdout prefixes and file contents are the ones in the `init-state.sh` header and body today.
3. `tests/acceptance/test_locate.py` covering the `scripts/locate.sh` resolution order in its header.
4. `CHANGELOG.md` `## Unreleased` entry for the harness.
5. Docs made untrue: `CLAUDE.md` says scripts are checked "in a scratch repo under `$TMPDIR`" by hand; that stays true for scripts without a test, but the line about checking a changed script should also name `commands.acceptance`. State `REPO.md` edits are not part of the diff: they ship through `On merge`.

The implementer runs `python3 -m unittest discover -s tests/acceptance` once, since this ticket builds the harness (acceptance-test skips it), and records the result in its report. Review checks that record. No existing test (`bot/tests`) depends on anything this ticket changes; the search for `tests/` and `acceptance` in `bot/tests` found none.

**Out of scope:** `test_lock.py`, `test_graph.py`, `test_discovery.py` (later ticket), `test_checkout.py`, `test_task_clones_migration.py`, `checkout.sh`, any script or migration change, the REPO.md `exemplars` entry (moves to the ticket that adds `test_lock.py`), the real `commands.acceptance` run by acceptance-test, any new dependency.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `python3 -m unittest discover -s tests/acceptance` exits 0 from the repo root, runs both new test files, and writes nothing under the real `~/.local/state`, the real repo's `.git`, or the network; the implementer records the run in its report.
- [ ] A `Scratch()` has the contracted layout: bare `origin` whose `main` has one commit, `code` cloned from it with `origin` set, a `factory` that is a clone with `code-factory.repo` pointing at `code`, a `project` whose `TASK-GRAPH.md` has no rows, and `REPO.md` in `factory` with `baseBranch: main` and `worktreeRoot: worktrees`. `Scratch(with_state=False)` stops after `code`. A test asserts both.
- [ ] `Scratch.env` is isolated: a test sets `CODE_FACTORY_DIR`, `CODE_FACTORY_LOCK_OWNER`, `CODE_FACTORY_DRIVE_PASS`, and `CODE_FACTORY_LOCK_LEASE` in the parent process and shows a script run through `Scratch.run` does not see them; `gh` on `PATH` is the stub and exits 1 until `stub_gh` rewrites it (a test shows both the default and a stubbed stdout and exit code).
- [ ] `Scratch.cleanup` removes `root`, and `ScratchCase` registers it so a failing test still cleans up. `Scratch.run` returns a text-mode `CompletedProcess`, applies a 60 s timeout, defaults `cwd` to `code`, and with `check=True` raises on a nonzero exit.
- [ ] `Scratch.add_row` adds a row visible to `scripts/graph.sh ... get <id>`; `Scratch.legacy_worktree(branch)` returns a path under `<factory>/<worktreeRoot>/` whose `.git` is a file, and `legacy_worktree(None)` makes a detached one named `scratch-legacy`. A test pins each, so a later ticket can rely on them.
- [ ] `test_init_state.py` cases fail when the script's behavior changes: a new state dir prints `created:`, has `.gitignore` containing `worktrees/`, and has `code-factory.repo` set to the code repo; a second run prints `exists:` and leaves the `.git/info/exclude` entry present exactly once; with the state branch on origin it prints `cloned:` and `from origin`; with the state branch only as a local branch it prints `from the local branch` and the clone's `origin` URL is the code repo's origin URL; with a state dir that is a worktree (`.git` is a file) it prints `worktree:` and exits 0.
- [ ] `test_locate.py` cases cover, each with a test that fails if the rule is reversed: `CODE_FACTORY_DIR` wins over every other source; `.claude/code-factory.json` `stateDir` relative resolves against the repo root; with neither, the default is `<code>/.claude/code-factory`; the legacy `<repo-parent>/<repo-name>-factory` dir is returned only when the default has no `.git`, and not when the default has one; running from inside the state dir resolves to the same dir as running from the repo root.
- [ ] `CHANGELOG.md` has an entry under `## Unreleased` for the harness.
- [ ] The tests carry no ticket ids, invariant numbers, or milestone ids, and follow common.md Tests (cases that differ only in input are table rows; shared setup lives in the fixture).
- [ ] `bash -n` passes for every `scripts/*.sh` and `python3 -m py_compile tests/acceptance/*.py` passes (the lint command after `On merge` includes it).
- [ ] No INVARIANTS.md regressions

## Open questions

none
