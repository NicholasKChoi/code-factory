# ENG-176: Record the base SHA a discovery scanner was launched at, not the one read at record time

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 40 (`scripts/discovery.sh` record option and a `base` subcommand, about 30 lines; prose in `pipelines/discovery.md` and `docs/guide.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md follow-up of ENG-172 ("`discovery.sh record` stamps the base SHA it reads at record time"), confirmed against the code

## Context

`scripts/discovery.sh record` stamps `sha` from `origin/<baseBranch>` as the local ref reads at record time, and `record` does not fetch. A scanner takes minutes, so any fetch in between (the manager's own pull, another `due`, a task checkout fetch) moves the ref, and `record` stamps a commit the scanner never read. `due` skips `docs` while its recorded `sha` equals the current `origin/<baseBranch>`, so those commits stay unscanned until the next one lands.

Cause: `scripts/discovery.sh`, the `sha=$(git rev-parse ... origin/$base ...)` line above the python heredoc, consumed by the `record` branch (`entry.update(... sha=sha)`). Only the `docs` scanner compares `sha`, so only it loses commits. The existing test `test_docs_waits_for_the_base_to_advance` records and then advances, never advancing between scanner launch and record, so it cannot see the gap. No other site stamps a SHA at record time (`grep` of `scripts/`, `pipelines/`, `commands/` finds `record` called only from `pipelines/discovery.md` step 3).

Docs: `pipelines/discovery.md` (the call block and step 3), `docs/guide.md` (the `DISC` row)

## Scope

- `scripts/discovery.sh`: add a `base <state dir>` subcommand that prints the SHA `record` would stamp today (the current `origin/<baseBranch>`, falling back to the local base branch) and exits non-zero with nothing printed when none resolves. Give `record` an optional `--sha <sha>` argument before the `key=value` pairs: when given, that value (verified to be a commit in the code repo; otherwise exit non-zero and change no state) is stamped as `sha` instead of the SHA read at record time. Without it, `record` behaves as today. Update the script's usage header and the usage error texts for both.
- `pipelines/discovery.md`: step 1 captures the base SHA with `discovery.sh base` once, before launching scanners, and passes it as each scanner's base-SHA window end; step 3 passes it back as `--sha`; the call block lists `base` and `--sha`. A statement that `record` stamps the base SHA as of record time becomes untrue.
- `docs/guide.md`: the `DISC` row lists the `discovery.sh` subcommands; add `base`.
- `agents/discovery.md`: only if a statement there says the stamped SHA is the base at record time (the search found none; leave it unchanged otherwise).
- Tests: add cases to `tests/acceptance/test_discovery.py`. Existing tests keep their assertions; tests of `record` without `--sha` keep the current-ref expectation.

**Out of scope:** making the scanner itself read a fixed SHA (a conservative earlier stamp only causes a later rescan, never a skip); a migration (the `discovery.json` format is unchanged); the `due` fetch.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Regression test: with `docs` recorded `--sha <S>` where `origin/<baseBranch>` has since advanced past `<S>` (and the code repo's ref updated), `record` stores `<S>`, and after backdating the interval `due` prints `docs`. At the base the same sequence stamps the advanced ref and `due` exits 1.
- [ ] `record` without `--sha` stamps the current `origin/<baseBranch>` as before (existing `test_docs_waits_for_the_base_to_advance` keeps its assertions).
- [ ] `record --sha` with a value that is not a commit in the repo exits non-zero and leaves `discovery.json` unchanged; a test covers it, including that a prior entry is not modified.
- [ ] `--sha` combined with `key=value` watermarks stores both; a test fails if the sha argument is stored as a watermark or the watermarks are dropped.
- [ ] `base` prints the SHA of the current `origin/<baseBranch>` and equals what `record` without `--sha` stamps in the same state; a test covers it.
- [ ] `pipelines/discovery.md` and `docs/guide.md` describe `base` and `--sha`, and no doc under `pipelines/` or `docs/` states that `record` stamps the base SHA as of record time (review reads each against the script).
- [ ] No INVARIANTS.md regressions

## Open questions

none
