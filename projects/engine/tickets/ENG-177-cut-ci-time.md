# ENG-177: Shard the CI acceptance suite and cancel superseded runs

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated
- **Unverified assumptions**: GitHub Actions `concurrency` with `cancel-in-progress` cancels an earlier run of the same group when a newer one starts, and a `cancel-in-progress` expression that is false for `push` events never cancels a `main` run, and a group keyed on `github.run_id` is unique per run; for a one-dimension `strategy.matrix`, `strategy.job-index` is the job's 0-based position and `strategy.job-total` the number of matrix jobs; a matrix job reports one check per shard; unit tests cannot exercise any of these
- **LOC estimate**: 50 (new `scripts/ci-shard.py` about 35 lines of logic; `.github/workflows/ci.yml` about 15 lines)
- **Depends on**: none
- **On merge**: REPO.md "## CI behavior": state that acceptance runs as parallel shards in its own matrix job, separate from the lint and unit job, and drop the "(about 1 minute)" timing
- **Source**: BACKLOG.md item "Cut CI time" (owner via session, 2026-11-28), workflow part only

## Context

CI runs the acceptance files (about 45) serially in one `unittest discover` step, which takes most of the run, and every superseded PR head keeps running. This ticket cuts wall time by running the acceptance files in parallel shards and cancelling superseded PR runs; it changes no test and no behavior of any plugin script.

## Scope

This is a Chore: no behavior the owner sees changes, and no pre-existing test assertion is edited.

- New `scripts/ci-shard.py` (stdlib only): `ci-shard.py <index> <count>` prints the acceptance test module names of shard `index` (0-based) of `count`, one per line. It lists `tests/acceptance/test_*.py` sorted by name and assigns by position modulo `count`, so a new test file lands in a shard with no workflow edit. Header states the contract and exit codes; its first line reads "Lists tests/acceptance/test_*.py in the repo that holds this script, sorted by name, and prints the module" followed by the rest of the sentence (replace the current wording); a non-integer, negative, zero-count, or out-of-range argument exits non-zero with a message on stderr. A shard may be empty when `count` exceeds the file count. Only the workflow calls it; no prompt calls it, so no `allow.sh` rule is needed.
- `.github/workflows/ci.yml`:
  - add a workflow-level `concurrency` whose group is keyed on the workflow and a per-PR value for pull requests and, for every other event, `github.run_id` (unique per run, so a push to `main` never shares a group with another run and nothing serializes or cancels main CI; the ref must not be the non-PR term, since a pending run in a group is cancelled when a newer one arrives), and whose `cancel-in-progress` is an expression true only when the event is `pull_request`, so a push to `main` is never cancelled;
  - split the acceptance step into its own matrix job. The matrix's list of shard values is the only place the shard count is written (respec 1): the new `scripts/ci-shard.py` call takes its index and count from the strategy context (`strategy.job-index`, `strategy.job-total`), never a literal count. It passes the script's output to `python3 -m unittest` run the way `commands.acceptance` runs discovery (modules importable as `discover -s tests/acceptance` imports them, including `fixture`); `fail-fast` false so every failing shard reports;
  - keep lint, bot dependency install, and bot unit tests in the existing `check` job, which no longer runs the acceptance suite;
  - the matrix job needs only checkout and Python setup (no acceptance file needs the discord.py library; `test_question_bot_stale.py` uses a fake venv python).
- New `tests/acceptance/test_ci_shard.py` on `fixture.py`'s style, covering the script and the workflow properties below. Load the script in-process (`importlib`, as `test_verdict.py` does) for the shard-cover test instead of one subprocess per call; keep a real subprocess run for the argument and exit-code cases and the unittest-invocation case. It reads `ci.yml` as text with the stdlib (line and regex matching over the file); it adds no YAML library, since plugin tests and scripts are stdlib only.
- Docs: `CLAUDE.md` and `docs/guide.md` quote `commands.acceptance` and the unit command; those stay true (`REPO.md` `commands.acceptance` is unchanged, a local run is still one discover). `REPO.md` `## CI behavior` says CI runs lint, unit, and acceptance with a timing; that becomes untrue. REPO.md lives on the state branch, so the implementer does not edit it; it is the `On merge` entry. No other doc (searched: the docs, README, CLAUDE.md, agents, commands, pipelines, references, and templates directories at `origin/main`) names `ci.yml` or its steps.
- Tests: no existing test reads `ci.yml` or depends on the acceptance step layout (searched the acceptance and bot test directories).

**Out of scope:** profiling or speeding up individual tests, balancing shards by measured duration, caching pip, dropping redundant steps, changing `REPO.md` commands, and branch-protection settings.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] For every shard count from 1 up to more than the number of acceptance files, the shards of the shard script together name every `tests/acceptance/test_*.py` module exactly once (disjoint, nothing missed); a test fails if one file is dropped or listed in two shards.
- [ ] A file added to `tests/acceptance` appears in exactly one shard without any edit to the workflow or script; a test adds a file in a scratch copy and checks it.
- [ ] Invalid arguments (non-integer, negative index, zero count, index >= count, missing arguments) exit non-zero and print nothing on stdout; each case is a test row.
- [ ] A shard's listed names are valid input to the unittest invocation the workflow uses: a test runs one real listed module through that invocation form and it passes.
- [ ] (respec 1) The shard count is defined once in `ci.yml`: a stdlib text test over the workflow finds the shard script called with its index and count taken from the matrix strategy context, and fails when the call passes a literal number for either argument or when no matrix job calls the script.
- [ ] (respec 1) A stdlib text test over `ci.yml` finds a workflow-level `concurrency` block whose group includes a per-PR term and whose `cancel-in-progress` is conditioned on the event being a pull request; it fails when `cancel-in-progress` is an unconditional `true`, the group has no per-PR term, or the group's non-PR term is a ref rather than `github.run_id` (respec 2).
- [ ] A new push to a PR cancels that PR's in-progress run; a push to `main` does not cancel another run, pending or running (live confirmation of the unverified assumptions, on the PR's own runs; the implementer records the run links).
- [ ] (respec 1) The full CI run on the PR passes with every shard green, and the slowest shard's duration is lower than the serial acceptance step's duration on the latest base run; the implementer records both durations with links to both runs (a measured result, not pinned in docs).
- [ ] (respec 2) Every `subTest` row and real-file assertion in `test_ci_shard.py` is shown able to fail: the implementer's report records, per row or assertion, the break applied (e.g. dropping a file, double-listing one, a literal count in the workflow) and that the test failed; a row with no recorded failing break is a review `test` finding.
- [ ] Pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-28

- Underspecified: criterion 5 required parsing YAML that no stdlib tool reads and compared two copies of the shard count; the concurrency config had no testable criterion; the timing criterion was vague against a stale figure; REPO.md `## CI behavior` was missed as a doc the change makes untrue.
- Changed: the shard count now lives only in the matrix list (script call reads `strategy.job-index`/`job-total`), with a stdlib text test; added a text test for the concurrency group and `cancel-in-progress` condition; timing is now slowest shard below the base serial step; REPO.md CI behavior goes under `On merge`; Context drops the stale counts.
- Branch work: none exists yet.

## Re-spec 2 - 2026-11-28

- Underspecified: the concurrency group's non-PR term was the ref, which cancels a pending main run when a newer push arrives, contradicting "never cancelled"; test break evidence and the script header wording were also left open.
- Changed: non-PR term is `github.run_id` and criterion 6 checks it; added a per-row failing-break criterion, the script header text, and in-process loading for the cover test.
- Branch work: `scripts/ci-shard.py`, the workflow split, and the test file stand; the concurrency group, header line, and test evidence need rework.
