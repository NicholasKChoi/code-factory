# ENG-002: Add acceptance cases for lock, graph, and discovery scripts

- **Type**: Chore
- **Component**: scripts
- **Milestone**: M1
- **Priority**: high
- **Risk**: standard
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: ~350 (tests only: `tests/acceptance/test_lock.py`, `test_graph.py`, `test_discovery.py`; no business logic)
- **Depends on**: ENG-001
- **On merge**: REPO.md exemplars: add `tests/acceptance/test_lock.py` (shows: ScratchCase; table cases over one script's exit codes)
- **Source**: M1 criterion M1.2 (lock, graph, discovery); design/M1.md sections "Harness coverage (M1.2)" and "REPO.md (state)"

## Context

ENG-001 builds the acceptance harness (`tests/acceptance/fixture.py`: `Scratch`, `ScratchCase`, `PLUGIN_ROOT`, the isolated env, `stub_gh`, `add_row`). `scripts/lock.sh` is a `criticalPaths` entry (a defect runs two managers on one project or blocks all), and `scripts/graph.sh` and `scripts/discovery.sh` decide what the manager works on and when scanners run; none has an automated test beyond a hand check in a scratch repo. This ticket pins each script's behavior as its usage header states it today, so later changes to them are caught.

## Scope

Test files only. No script, migration, template, or prompt changes, and no change to the behavior the owner sees. No existing test changes its assertions (ENG-001's harness tests and `bot/tests` stay as they are).

Read the end state of `tests/acceptance/fixture.py` from ENG-001's branch tip (`git show <branch>:tests/acceptance/fixture.py`) until it is integrated, and use its names exactly. Each file is a `ScratchCase` subclass module with no `__init__.py`, shaped like ENG-001's `test_init_state.py` and `test_locate.py`. Cases that differ only in input and expected value are table rows. Shared setup lives in the fixture or a helper in the file.

1. `tests/acceptance/test_lock.py`, over `scripts/lock.sh` (header and `python3` body: owner, mode, lease, `CODE_FACTORY_DRIVE_PASS`). Cases from the design: acquire prints `ACQUIRED`; a second owner gets `HELD` and exit 3; `--force` takes it over; re-acquire by the holder updates the mode; `phase` by a non-holder exits 3; `release`; a lapsed lease can be acquired by another owner; `status` lists only live locks; `renew` and `end` by owner; release under `CODE_FACTORY_DRIVE_PASS=1` keeps the loop's lock; no owner exits 2. Owners are set per call through `Scratch.run(env=...)` (`CODE_FACTORY_LOCK_OWNER` or `CLAUDE_CODE_SESSION_ID`). Read `run`'s `env` handling at ENG-001's branch tip: if the dict replaces `Scratch.env` instead of overlaying it, pass `{**s.env, ...}` so `XDG_STATE_HOME` and the rest of the isolation survive; do not change `fixture.py` for this. The fixture sets `CLAUDE_CODE_SESSION_ID`, so the no-owner case must blank it (and `CODE_FACTORY_LOCK_OWNER`) explicitly. Lock files land under the fixture's `XDG_STATE_HOME`. This file is the harness exemplar for "table cases over one script's exit codes", so it carries the exit-code table.
2. `tests/acceptance/test_graph.py`, over `scripts/graph.sh` using `Scratch.add_row` and the fixture project's `TASK-GRAPH.md`: get, set, add, list with columns; `archive` moves the row and creates `ARCHIVE.md` with the header once; archive refused while a live row depends on it and allowed when the dependent is `integrated`; a value with a pipe or newline rejected; unknown column; `add` of an existing id; `get` of a missing id.
3. `tests/acceptance/test_discovery.py`, over `scripts/discovery.sh due` and `record`, using the fixture's `REPO.md` (copied from `templates/REPO.md`) and `Scratch.stub_gh`: with no `discovery.json` every scanner with an interval is due; a `""` interval is never due; an interval not yet passed is not due; `docs` is not due when the base SHA equals its recorded `sha` and is due once the base has advanced on origin (the test backdates `at` in `discovery.json` past the interval, because `record` stamps `at` as now and the shortest interval unit is one minute); `standalone` is due early when the stub `gh` prints an issue number above `marks.issue`, and not when `gh` fails; `record` stamps `at` and `sha` and merges `key=value` marks; `record` of an unknown scanner fails. Tests edit `REPO.md` `discovery` values and `discovery.json` in the fixture's state dir only.
4. `CHANGELOG.md` `## Unreleased` entry for the new acceptance cases.
5. Docs made untrue: none found. ENG-001's `CLAUDE.md` line already names `commands.acceptance`; no README or guide text lists which scripts have acceptance cases (grep `acceptance` in `README.md` and `docs/guide.md` before finishing, and fix any statement the new files make stale).

A case that fails because a script disagrees with its own header is a finding, not a fix: record it in the report as a BACKLOG candidate (file, symbol, the header line it contradicts) and mark the case with `unittest.expectedFailure` and a one-line reason, so the suite stays green and the gap is visible. Do not edit a script.

The implementer runs `python3 -m unittest discover -s tests/acceptance` once, since this ticket extends the harness (acceptance-test skips it), and records the result in its report. Review checks that record.

**Out of scope:** `test_checkout.py`, `test_task_clones_migration.py`, any script or migration change, `fixture.py` changes beyond what a helper these tests need strictly requires (if one is needed, add it to the fixture as ENG-001's contract allows and say so in the report), the REPO.md `exemplars` entry itself (ships through `On merge`).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `python3 -m unittest discover -s tests/acceptance` exits 0 from the repo root and runs the three new files alongside ENG-001's; nothing is written under the real `~/.local/state`, the real repo's `.git`, or the network. The implementer records the run in its report.
- [ ] Pre-existing tests (ENG-001's acceptance tests and `bot/tests`) keep their assertions and still pass; `git diff` shows no change under `scripts/`, `migrations/`, `templates/`, `agents/`, `commands/`, `pipelines/`, or `bot/`.
- [ ] `test_lock.py` covers every lock case in Scope item 1 with a test that fails if the rule is reversed. In particular: a second owner gets `HELD` with exit 3 while the first owner's lock is live and gets `ACQUIRED` once the lease has lapsed; `--force` succeeds against a live holder; `phase` by a non-holder exits 3 and leaves the holder's phase unchanged; `status` omits a lapsed lock; release under `CODE_FACTORY_DRIVE_PASS=1` leaves the lock in place while a plain release removes it; no owner exits 2.
- [ ] (respec 1) After an acquire, `test_lock.py` asserts a lock file exists under `<fixture XDG_STATE_HOME>/code-factory`, so a run that escaped the fixture's isolation fails the test; every lock call passes the fixture's isolated env with only the owner variables changed.
- [ ] `test_lock.py` asserts a precondition before each mutation it checks (the opposite state first: the lock absent before acquire, held before release, the old mode before the update), so the assertion cannot pass on an unchanged state.
- [ ] `test_graph.py` covers every graph case in Scope item 2. In particular: `archive` appends the row to `ARCHIVE.md` and removes it from `TASK-GRAPH.md`, and a second archive does not repeat the `ARCHIVE.md` header; archive of a row with a live dependent exits nonzero and leaves both files unchanged, and the same archive succeeds after the dependent's status is `integrated`; a rejected value (pipe, newline) and an unknown column leave `TASK-GRAPH.md` byte-identical.
- [ ] `test_discovery.py` covers every discovery case in Scope item 3. In particular: the `docs` case (respec 1) records a run, backdates `at` in `discovery.json` past the interval, and asserts `docs` is not printed while the base SHA equals the recorded `sha`, then advances the base on origin and asserts `docs` is printed; the `standalone` early-due case fails if the stub `gh` exit code is ignored; each case asserts only the scanner it is about in the printed output (`standalone` and `milestone` may stay due and decide the exit code, so the exit code is asserted only where the case controls every scanner) (respec 1).
- [ ] Each test table (exit codes, columns, scanners) is a table test, not copied blocks; setup shared by three or more tests is in the fixture or a helper in the file.
- [ ] The tests carry no ticket ids, invariant numbers, or milestone ids, and follow common.md Tests.
- [ ] `CHANGELOG.md` has an entry under `## Unreleased`.
- [ ] `python3 -m py_compile tests/acceptance/*.py` passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-14

- Underspecified: the `docs` discovery case contradicted itself (the SHA rule only decides once the interval has passed), and `run(env=...)` overlay-versus-replace was unstated, so isolation was unobservable.
- Changed: Scope items 1 and 3 and the discovery and lock criteria now state backdating `at`, per-scanner assertions, `{**s.env, ...}` handling, blanking the owner, and an observable lock-file location check.
- Stands: all other scope and criteria are unchanged; no branch work exists yet.

## Rework 1 - 2026-11-14 (review)

Bounced by review at tip b26c3c02291dab22877f4e03b0ad579eb47a74da (report reports/ENG-002-review-1.md). No earlier gate had passed it.

Findings:
- `tests/acceptance/test_lock.py:156`: the exit-code table row "release of a missing lock" runs after the "acquire with an owner" row, so alice's lock exists and the row releases a held lock. Deleting `os.path.exists(path) and ` at `scripts/lock.sh:139` makes release of a missing lock exit 1 and the test still passes.

Required fixes:
- [ ] Move the "release of a missing lock" row to be the first entry in `cases` so no lock exists when it runs.
- [ ] Replace line 161 with `self.assertEqual(self.read_lock()["owner"], "alice")`.
- [ ] Re-run `python3 -m unittest discover -s tests/acceptance` and record the result.

## Rework 2 - 2026-11-14 (review)

Bounced by review at tip 43dc2871f25352cab65d0a4bb00aff6caaf08904 (report reports/ENG-002-review-2.md). Rework 1's fixes landed; this is a separate test-row defect.

Findings:
- `tests/acceptance/test_discovery.py:92`: `test_standalone_not_early_for_an_older_issue_or_failing_gh` claims an "older issue" check but no subtest uses an issue below the mark. Changing `> mark` to `!= mark` at `scripts/discovery.sh:55` passes the whole file.

Required fixes:
- [ ] Add the row `("older issue", {"stdout": "3"})` to the subtest tuple at `test_discovery.py:97` (with `issue=5` recorded and the 24h interval not passed, `due()` returns `(1, [])`).
- [ ] Mutation-check it: `> mark` to `!= mark` at `discovery.sh:55` must fail the file; revert, and re-run `python3 -m unittest discover -s tests/acceptance`.
