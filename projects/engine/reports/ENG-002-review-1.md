# ENG-002 review 1

- Branch: eng-002-acceptance-cases-lock-graph-discovery, tip b26c3c02291dab22877f4e03b0ad579eb47a74da, base main (118c181). Full review.
- Verdict: **REQUEST CHANGES** (one blocking `test` finding)

## Blocking findings

1. `tests/acceptance/test_lock.py:156` - test - The exit-code table row `("release of a missing lock", ALICE, ("release", project), 0)` runs right after the row `"acquire with an owner"` (line 155), so alice's lock exists when it runs. The row releases a held lock, not a missing one. The missing-lock case its name claims is never exercised. Why it matters: dropping the `os.path.exists(path) and` guard at `scripts/lock.sh:139` makes `release` of a missing lock crash with FileNotFoundError (exit 1). This table still passes because the file exists at that point. Direction: move that row to the first position in `cases`, before any acquire. Precondition: setUp gives a fresh scratch, so there is no lock file. Before the change, release exits 1 under the mutation. After the change, it exits 0 and leaves no file. Then replace line 161 (`self.assertEqual(len(self.lock_files()), 0)`, which assumes the release removed alice's lock) with `self.assertEqual(self.read_lock()["owner"], "alice")`. With the reordered rows, alice's acquire is the last write. Mutation it must fail on: delete `os.path.exists(path) and ` from `scripts/lock.sh:139`.

## Spec gaps

None.

## Acceptance criteria

- Unittest discover exits 0, runs the three new files, and stays isolated: **pass**. This is the implementer's record (`Ran 60, OK (expected failures=1)`). I did not run it myself (review runs no acceptance tests). Isolation: every script call goes through `Scratch.run`, which overlays `Scratch.env` (`fixture.py` `run`: `merged = dict(self.env); merged.update(env)`). That keeps `XDG_STATE_HOME`, `GIT_CONFIG_GLOBAL`, `TMPDIR`, and the stub `gh` on PATH. Discovery fetches from the scratch bare origin, and `gh` is the stub.
- No changes to pre-existing tests or protected dirs: **pass**. `git diff --name-only main...HEAD` lists only CHANGELOG.md and the three new test files.
- `test_lock.py` covers every Scope 1 case and fails when a rule is reversed: **pass**. HELD with exit 3 while live (`:52`), ACQUIRED after the lapse (`:59`, via a backdated `renewedEpoch`), `--force` (`:66`), mode update (`:72`), non-holder `phase` exits 3 and the phase stays the same (`:85`), release (`:92`), drive-pass release keeps the lock (`:105`), `status` omits a lapsed lock (`:112`), renew and end (`:121-141`), no owner exits 2 (table). This holds apart from blocking finding 1, which concerns an extra row beyond Scope.
- (respec 1) A lock file exists under the fixture's `XDG_STATE_HOME/code-factory`, and calls change only the owner vars: **pass**. See `:23` and `:46-50`. `lock()` passes only owner vars plus `CODE_FACTORY_DRIVE_PASS` in the one drive-pass test, which the criterion's scope allows.
- A precondition is checked before each mutation: **pass**. Lock absent (`:46`), mode `build` (`:74`), phase `starting` (`:80`), file count 1 before release (`:94`), empty status before renew (`:124`). Force and lapse assert `owner == "bob"`, a state the file cannot hold before the call.
- `test_graph.py` covers every Scope 2 case: **pass**. Archive moves the row and writes the header once (`:64`). Archive is refused and both files stay unchanged, then it succeeds after `integrated` (`:81`). Pipe, newline, and unknown column leave the file byte-identical (table `:95`). Add of an existing id and get of a missing id are covered.
- `test_discovery.py` covers every Scope 3 case: **pass**. In the `docs` case, record, backdate, not due, push to origin, due (`:70`). The gh-fails subtest (`:98`) catches an ignored `gh` exit code. Every case that asserts an exit code first calls `only(...)`, which turns off the other scanners. The two cases without `only` (`:46`, `:50`) control all three scanners through the intervals and the absent state.
- Tables are table tests and shared setup sits in helpers: **pass**. Lock exit codes, graph rejected inputs, discovery empty intervals and standalone stubs and record rejects all use `subTest` loops. The shared helpers are `LockCase`, `GraphTest.ok/run_graph/row_ids`, and `DiscoveryTest.only/backdate/record`.
- No ticket ids, and the tests follow common.md Tests: **fail**. See finding 1. No ticket, invariant, or milestone ids appear anywhere.
- CHANGELOG entry: **pass**. Its sentence about the expected failure is true: with no args, `printf '%s\037' "$@"` emits one empty field, so awk gets `na=1` and `a[1]=""` and fails with `unknown column: ` at `scripts/graph.sh:30,55,71`.
- `py_compile`: **pass** (part of the lint run).
- No INVARIANTS regressions: **pass**. No invariant's `Paths:` matches the diff (tests and the changelog only).

Chore check: the diff changes no behavior the owner sees and no pre-existing assertion.

## Invariants touched

None by path. "Merging stays gated" covers `scripts/**`, but no script changed, and the tests call no `gh pr` command (`gh` is a stub).

## Lint

`commands.lint` exit 0.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `tests/acceptance/test_discovery.py:107`: `assertGreater(entry["at"], 0)` would accept a wrong timestamp. `assertAlmostEqual(entry["at"], time.time(), delta=60)` would pin "stamps as now".
- `tests/acceptance/test_discovery.py:92`: the method name says "older issue", but the subtest uses an issue equal to the mark (`"issue at the mark"`). That boundary is the stronger check, and the subtest label is accurate. Renaming the method to `..._at_the_mark_or_failing_gh` would match it.
- `tests/acceptance/test_lock.py:161`: as written, it does not show that the no-owner rows wrote nothing. Alice's acquire would overwrite a no-owner write at the same path anyway. Finding 1 replaces this line.
- BACKLOG candidate (the implementer's, confirmed): `scripts/graph.sh` `list` with no columns exits 1 (`:30` `printf '%s\037' "$@"` with no args). This contradicts header line 7, `list [col ...]`.

## Coverage

- Reviewed: `tests/acceptance/test_lock.py`, `test_graph.py`, `test_discovery.py`, and `CHANGELOG.md`, each against `scripts/lock.sh`, `scripts/graph.sh`, `scripts/discovery.sh`, and `tests/acceptance/fixture.py` at the tip. I also checked `templates/REPO.md` to confirm the `set_interval` regex matches only the `discovery` block's direct children (lines 87, 88, 90).
- Siblings compared: `tests/acceptance/test_locate.py` and `test_init_state.py`. The new files follow their shape (a `ScratchCase` subclass, a per-script run helper, `unittest.main` guard). Neither sibling has a table, so the `subTest` loops are the first table style in the harness, and that is unittest's standard idiom.
- UI inspection: not applicable (no UI; `commands.preview` is empty).
- REPO.md Review checklist: Every diff ran; the CHANGELOG entry is present, and no REPO.md field or plugin path changed. The Scripts section does not apply, since the diff only adds tests.
- Not run: the acceptance suite (owned by acceptance-test, and the implementer recorded the run for this ticket). I did not run the mutation checks the implementer reports. I re-derived finding 1's mutation from reading the code.
