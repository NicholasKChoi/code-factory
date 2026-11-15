# ENG-002 review 2

- Branch: eng-002-acceptance-cases-lock-graph-discovery, tip 43dc2871f25352cab65d0a4bb00aff6caaf08904, base main (118c181). Full review (previous tip b26c3c0).
- Verdict: **REQUEST CHANGES** (one blocking `test` finding)

## Rework 1 fixes

- The "release of a missing lock" row is now first in `cases` (`tests/acceptance/test_lock.py:148`): **landed**. setUp gives a fresh scratch, so no lock file exists when it runs, and the mutation at `scripts/lock.sh:139` makes it exit 1. The implementer reports that this row then fails with `1 != 0`.
- The final assertion is now `self.assertEqual(self.read_lock()["owner"], "alice")` (`:161`): **landed** verbatim.
- Re-run recorded: `Ran 60 tests, OK (expected failures=1)` (implementer-2).
- The delta `b26c3c0..HEAD` touches only those two lines.

## Blocking findings

1. `tests/acceptance/test_discovery.py:92` - test - The method `test_standalone_not_early_for_an_older_issue_or_failing_gh` claims an "older issue" check that its assertions do not make. Its subtests stub only an issue equal to the mark (`"5"` against `issue=5`) and a failing `gh`. No subtest uses an issue numbered below the mark. Why it matters: change `> mark` to `!= mark` at `scripts/discovery.sh:55` (in `new_issue`). Under that change, a newest open issue below the watermark makes `standalone` due early, and every test in the file still passes. Review 1 filed this as a non-blocking note. The Bar does not allow that downgrade for a name that over-claims. Direction: add a row to the subtest tuple at `:97`: `("older issue", {"stdout": "3"})`. Precondition: the test has already recorded `issue=5`, and the 24h interval has not passed because `record` stamps `at` as now. Before the change, `due()` returns `(1, [])`. After the `!=` change, it returns `(0, ["standalone"])`. Keep the method name.

## Spec gaps

None.

## Acceptance criteria

- Discover exits 0, runs the three new files, and stays isolated: **pass**. This is the implementer's record (`Ran 60 ... OK (expected failures=1)`). I did not run it, because review runs no acceptance tests. Every call goes through `Scratch.run`, which overlays `Scratch.env` (`fixture.py:58-60`). That keeps `XDG_STATE_HOME`, `GIT_CONFIG_GLOBAL`, `TMPDIR`, and the stub `gh` on PATH. Discovery fetches only from the scratch bare origin.
- Pre-existing tests unchanged, and no change under protected dirs: **pass**. `git diff --stat main...HEAD` shows only CHANGELOG.md plus `test_lock.py`, `test_graph.py`, and `test_discovery.py`.
- `test_lock.py` covers every Scope 1 case and fails when a rule is reversed: **pass**. HELD with exit 3 while live (`:52`). ACQUIRED after the lapse (`:59`). `--force` (`:66`). Mode update (`:72`). Non-holder `phase` exits 3 and the phase stays the same (`:85`). Release (`:92`). Drive-pass release keeps the lock (`:105`). `status` omits a lapsed lock (`:112`). Renew and end by owner (`:121-141`). No owner exits 2 (table `:149-151`).
- (respec 1) A lock file exists under the fixture's `XDG_STATE_HOME/code-factory`, and only owner vars change: **pass** (`:23`, `:46-50`, `:15`).
- A precondition is asserted before each mutation: **pass**. Lock absent (`:46`). Mode `build` (`:74`). Phase `starting` (`:80`). One file before release (`:94`). Empty status before renew (`:124`). The missing-lock release now runs with no lock present (`:148`).
- `test_graph.py` covers every Scope 2 case: **pass**. Archive moves the row and writes the header once (`:64`). A second archive that rewrote the file would lose `| T-1 |`, and one that appended the header would count two. Archive is refused with both files unchanged, then allowed after `integrated` (`:81`). Pipe, newline, unknown column, existing id, and missing id each leave the graph byte-identical (table `:95`). `get` of a missing id (`:120`).
- `test_discovery.py` covers every Scope 3 case: **pass** for coverage. The `docs` case runs record, backdate, not due, push, then due (`:70`). Removing the fetch or the SHA rule fails it. The gh-fails subtest catches an ignored exit code (`:98`). Exit codes are asserted only after `only(...)` or in cases that control all three scanners (`:46`, `:50`). The test-quality defect is finding 1.
- Table tests, and shared setup in helpers: **pass**. Tables: lock exit codes, graph rejected inputs, discovery empty intervals, the standalone stubs, and record rejects. Helpers: `LockCase`, `GraphTest.ok/run_graph/row_ids`, and `DiscoveryTest.only/backdate/record`.
- No ids, and common.md Tests followed: **fail**. See finding 1. A grep for `ENG-|M1|INV` in the three files finds nothing.
- CHANGELOG entry: **pass**. Each claim matches the tests. The expected-failure sentence is true: with no args, `printf '%s\037' "$@"` yields one empty field, so `scripts/graph.sh` awk sets `na=1` and fails with `unknown column: ` and exit 1. Header line `list [col ...]` marks the columns optional.
- `py_compile`: **pass** (inside `commands.lint`).
- No INVARIANTS regressions: **pass**.

Chore check: no behavior the owner sees changes, and no pre-existing test assertion changes.

## Invariants touched

None by path. The diff is tests and the changelog only. "Merging stays gated" (`scripts/**`) still holds: no script changed, and the tests call only the stub `gh`.

## Spec checklist

The Contracts, Scope, and Naming items hold: no Key surfaces change, nothing is out of scope, and there are no open questions. Every Engine invariants item is path-scoped to dirs the diff does not touch.

## Lint

`commands.lint` exit 0.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `tests/acceptance/test_discovery.py:107`: `assertGreater(entry["at"], 0)` is loose. A wrong unit (ms) would still fail `test_interval_not_yet_passed_is_not_due_until_backdated`. `assertAlmostEqual(entry["at"], time.time(), delta=60)` would pin "stamps as now" here directly.
- BACKLOG candidate (confirmed again): `scripts/graph.sh` `list` with no columns exits 1, contradicting its header line `list [col ...]`. The test pins it as `expectedFailure` at `tests/acceptance/test_graph.py:115`.

## Coverage

- Reviewed in full at the tip: `tests/acceptance/test_lock.py`, `test_graph.py`, `test_discovery.py`, and `CHANGELOG.md`. I checked each against `scripts/lock.sh`, `scripts/graph.sh`, `scripts/discovery.sh`, `tests/acceptance/fixture.py`, `templates/REPO.md` (the `set_interval` regex matches only the direct children at lines 87, 88, and 90), and `templates/TASK-GRAPH.md` (14 columns, matching `test_graph.py:33`). I also compared the files against design/M1.md "Harness coverage (M1.2)".
- Siblings: `tests/acceptance/test_locate.py` and `test_init_state.py`. The new files match their shape: a `ScratchCase` subclass, a per-script run helper, and a `unittest.main` guard.
- Scope item 5: `README.md`, `docs/guide.md`, and `CLAUDE.md` have no statement that the new files make stale.
- REPO.md Review checklist: I ran Every diff. The CHANGELOG entry is present, and no REPO.md field, state format, or plugin path changed. The Scripts, Bot, and Hook sections do not apply.
- UI inspection: not applicable (no UI; `commands.preview` is empty).
- Not run: the acceptance suite and any mutation checks. Finding 1's mutation comes from reading `new_issue`.
