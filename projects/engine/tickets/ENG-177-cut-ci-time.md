# ENG-177: Shard the CI acceptance suite and cancel superseded runs

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated
- **Unverified assumptions**: GitHub Actions `concurrency` with `cancel-in-progress` cancels an earlier run of the same group when a newer one starts, and a `strategy.matrix` job reports one check per shard; unit tests cannot exercise either
- **LOC estimate**: 50 (new `scripts/ci-shard.py` about 35 lines of logic; `.github/workflows/ci.yml` about 15 lines)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Cut CI time" (owner via session, 2026-11-28), workflow part only

## Context

CI runs the 45 acceptance files serially in one `unittest discover` step, about 532 s of a 9.5 min run, and every superseded PR head keeps running. This ticket cuts wall time by running the acceptance files in parallel shards and cancelling superseded runs; it changes no test and no behavior of any plugin script.

## Scope

This is a Chore: no behavior the owner sees changes, and no pre-existing test assertion is edited.

- New `scripts/ci-shard.py` (stdlib only): `ci-shard.py <index> <count>` prints the acceptance test module names of shard `index` (0-based) of `count`, one per line. It lists `tests/acceptance/test_*.py` sorted by name and assigns by position modulo `count`, so a new test file lands in a shard with no workflow edit. Header states the contract and exit codes; a non-integer, negative, zero-count, or out-of-range argument exits non-zero with a message on stderr. A shard may be empty when `count` exceeds the file count.
- `.github/workflows/ci.yml`:
  - add a workflow-level `concurrency` group keyed on the workflow and the PR ref (or the ref for pushes to `main`) with `cancel-in-progress` true for pull requests only, so a push to `main` is never cancelled;
  - split the acceptance step into its own matrix job over shard indexes that runs the new `scripts/ci-shard.py` and passes its output to `python3 -m unittest` run the way `commands.acceptance` runs discovery (modules importable as `discover -s tests/acceptance` imports them, including `fixture`); `fail-fast` false so every failing shard reports;
  - keep lint, bot dependency install, and bot unit tests in the existing job, which no longer runs the acceptance suite;
  - the matrix job needs only checkout and Python setup (it does not install bot dependencies unless a test needs them: the implementer checks).
- New `tests/acceptance/test_ci_shard.py` on `fixture.py`'s style, covering the script.
- Docs: `CLAUDE.md` and `docs/guide.md` quote `commands.acceptance` and the unit command; those stay true (`REPO.md` `commands.acceptance` is unchanged, a local run is still one discover). Search found no other doc describing the CI steps.

**Out of scope:** profiling or speeding up individual tests, balancing shards by measured duration, caching pip, dropping redundant steps, changing `REPO.md` commands, and branch-protection settings.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] For every shard count from 1 up to more than the number of acceptance files, the shards of the shard script together name every `tests/acceptance/test_*.py` module exactly once (disjoint, nothing missed); a test fails if one file is dropped or listed in two shards.
- [ ] A file added to `tests/acceptance` appears in exactly one shard without any edit to the workflow or script; a test adds a file in a scratch copy and checks it.
- [ ] Invalid arguments (non-integer, negative index, zero count, index >= count, missing arguments) exit non-zero and print nothing on stdout; each case is a test row.
- [ ] A shard's listed names are valid input to the unittest invocation the workflow uses: a test runs one real listed module through that invocation form and it passes.
- [ ] The workflow runs the acceptance suite as a matrix job whose shard indexes cover `0..count-1` of the count `ci-shard.py` is called with; a test (or the lint step) parses `ci.yml` and fails when the matrix values and the count passed to the script disagree.
- [ ] A new push to a PR cancels that PR's in-progress run; a push to `main` does not cancel another run (verified on the PR's own runs; implementer records the run links).
- [ ] The full CI run on the PR passes with every shard green and the acceptance wall time well below the serial 532 s; the implementer records per-shard durations in the report (a measured result, not pinned in docs).
- [ ] Pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
