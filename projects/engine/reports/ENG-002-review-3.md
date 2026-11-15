# ENG-002 review 3

- Branch: eng-002-acceptance-cases-lock-graph-discovery, tip e408d1a5cf64615fe44ea9e2872e8ebf5bbc1bb6, base main (118c181). Full review (previous tip 43dc287), with mutation checks run.
- Verdict: **APPROVE**

## Rework 2 fixes

- The row `("older issue", {"stdout": "3"})` is in the subtest tuple at `tests/acceptance/test_discovery.py:97`: **landed** verbatim. The method name is unchanged.
- Mutation check: I ran it myself. Both `> mark` → `!= mark` and `> mark` → `>= mark` at `scripts/discovery.sh:55` fail `test_discovery.py`.
- Delta `43dc287..HEAD`: one added line. It touches nothing else.

## Blocking findings

None.

## Spec gaps

None.

## Mutation checks (run in the review worktree, scripts restored after each)

The caller asked for mutation checks. To run them, I ran the acceptance test files in my own review worktree, one file per mutation. The runner was `.review-scratch/mutate.py`. It applies one mutation, runs that file, restores the script, and moves to the next. After all mutations ran, `git status` showed `scripts/` clean.

Baseline at the tip: `Ran 60 tests ... OK (expected failures=1)`. This matches the implementer-3 record.

47 mutations. 45 killed, 2 survived:

- `lock.sh` (16, all killed). The mutations were:
  - the lease check dropped from acquire;
  - `--force` ignored;
  - reacquire not updating the mode;
  - phase allowed for a non-holder;
  - the drive-pass branch disabled;
  - release removing another owner's live lock;
  - release of a missing lock crashing;
  - status listing lapsed locks;
  - renew/end ignoring the owner;
  - renew as a no-op;
  - end as a no-op;
  - the no-owner check dropped;
  - `live` inverted;
  - the lock dir moved out of `XDG_STATE_HOME` (15 failures, so the isolation check is real);
  - the HELD exit code changed 3→4;
  - the unknown-command exit code changed 2→1.
- `discovery.sh` (15, 14 killed). The killed mutations were:
  - `!=` and `>=` for `> mark`;
  - the gh exit code ignored;
  - the docs SHA rule inverted or dropped;
  - the fetch removed;
  - the interval comparison inverted;
  - an empty interval treated as due;
  - marks replaced instead of merged;
  - record writing an empty sha;
  - record writing a past `at`;
  - an unknown scanner accepted;
  - `due` always exiting 0;
  - a bad `key=value` mark accepted.

  **Survived:** applying the early-due issue rule to every scanner (`not (scanner == "standalone" and new_issue(last))` → `not new_issue(last)`). See the notes below. No acceptance criterion asks for that case.
- `graph.sh` (16, 15 killed). The killed mutations were:
  - pipe allowed;
  - newline allowed;
  - the dependency check ignored;
  - `integrated` still counted as live;
  - the header written on every archive;
  - add of a duplicate id allowed;
  - an unknown column allowed on set/add;
  - an unknown column allowed on list;
  - archive dropping the row;
  - archive keeping the row in the graph;
  - list column order reversed;
  - add inserting at the top;
  - get of a missing id succeeding;
  - set of a missing id succeeding.

  **Survived:** `found = NR` → `found = NR` only on first match. This is an equivalent mutant, since ids are unique.

None of these runs wrote a lock to the real `~/.local/state/code-factory`. The one `manager-*.json` there belongs to the live drive loop (owner `drive-...`, project engine).

## Acceptance criteria

- Discover exits 0 from the repo root, runs the three new files, and stays isolated: **pass**. The implementer recorded `Ran 60 ... OK (expected failures=1)`, and my baseline run matches it. Isolation holds because `Scratch.run` overlays `Scratch.env` (`fixture.py:58-60`). The XDG-escape mutation also kills 15 tests.
- Pre-existing tests unchanged, and nothing changed under the protected dirs: **pass**. `git diff --name-only main...HEAD` lists only `CHANGELOG.md` and the three new test files.
- `test_lock.py` covers every Scope 1 case and fails when a rule is reversed: **pass**. Every lock rule mutation is killed.
- (respec 1) A lock file exists under the fixture's `XDG_STATE_HOME/code-factory`, and only the owner variables change: **pass** (`test_lock.py:15`, `:23`, `:46-50`).
- A precondition is asserted before each mutation: **pass**. The checks are:
  - the lock absent before acquire (`:46`);
  - the mode before the update (`:74`);
  - the phase before the change (`:80`);
  - one lock file before release (`:94`);
  - an empty status before renew (`:124`);
  - the missing-lock release running first in the table (`:148`).
- `test_graph.py` covers every Scope 2 case: **pass**. Every graph rule mutation is killed. One case is pinned as `expectedFailure`, as Scope allows: `list` with no columns (`:115`).
- `test_discovery.py` covers every Scope 3 case: **pass**. The docs record/backdate/advance sequence is at `:70`. The gh exit code test is at `:98`, and the gh-exit mutation kills it. Each case asserts only its own scanner after `only(...)`.
- Table tests, and shared setup in helpers: **pass**.
- No ids, and common.md Tests followed: **pass**. A grep for `ENG-|M1|INV` finds nothing. Every test can fail, as the mutations show.
- CHANGELOG entry: **pass**. Each claim in it matches the tests.
- `py_compile`: **pass** (it runs inside `commands.lint`).
- No INVARIANTS regressions: **pass**.

Chore check: no behavior the owner sees changes, and no pre-existing test assertion changes.

## Invariants touched

None by path. The diff is tests and the changelog only. "Merging stays gated" (`scripts/**`) holds: no script changed, and the tests call only the stub `gh`.

## Spec checklist

The Contracts, Scope, and Naming items hold. All Engine invariants items are path-scoped to dirs this diff does not touch.

## Lint

`commands.lint`: exit 0.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `scripts/discovery.sh:6-8` header: "`standalone` is also due before its interval when an open issue is numbered above its `issue` watermark." No test pins that only `standalone` gets the early-due rule. Applying `new_issue` to every scanner survives the suite. A follow-up row in `test_standalone_is_due_early_for_a_newer_issue` would close this: run `only("standalone", "milestone")`, record both, stub `gh` printing `7`, and expect `["standalone"]`. This is outside this ticket's criteria.
- `tests/acceptance/test_discovery.py:107`: `assertGreater(entry["at"], 0)` is loose, as review 2 also noted. The "record at not now" mutation is still killed elsewhere (5 failures).
- BACKLOG candidate, confirmed again: `scripts/graph.sh` `list` with no columns exits 1, which contradicts its header line `list [col ...]`. It is pinned as `expectedFailure` at `test_graph.py:115`.

## Coverage

- Reviewed in full at the tip:
  - `tests/acceptance/test_lock.py`, `test_graph.py`, `test_discovery.py`, and `CHANGELOG.md`;
  - checked against `scripts/lock.sh`, `scripts/graph.sh`, `scripts/discovery.sh`, `tests/acceptance/fixture.py`, and `templates/REPO.md`. The `set_interval` regex hits only lines 87, 88, and 90; the `autoFile` children are indented 4 spaces and are not matched.
- Siblings: `test_locate.py` and `test_init_state.py`. The new files match their shape.
- Scope item 5: the `acceptance` mentions in `README.md` and `docs/guide.md` are about the gate, not about which scripts have cases. Nothing in them is made stale.
- REPO.md Review checklist: Every diff applied. The Scripts, Bot, and Hook sections do not apply, because the diff has no script changes.
- UI inspection: not applicable (no UI; `commands.preview` is empty).
