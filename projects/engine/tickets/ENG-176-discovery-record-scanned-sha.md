# ENG-176: Record the base SHA a discovery scanner was launched at, not the one read at record time

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 45 (`scripts/discovery.sh` record option and a `base` subcommand, about 35 lines; prose in `pipelines/discovery.md` and `docs/guide.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md follow-up of ENG-172 ("`discovery.sh record` stamps the base SHA it reads at record time"), confirmed against the code

## Context

`scripts/discovery.sh record` stamps `sha` from `origin/<baseBranch>` as the local ref reads at record time, and `record` does not fetch. A scanner takes minutes, so any fetch in between (the manager's own pull, another `due`, a task checkout fetch) moves the ref, and `record` stamps a commit the scanner never read. `due` skips `docs` while its recorded `sha` equals the current `origin/<baseBranch>`, so those commits stay unscanned until the next one lands.

Cause: `scripts/discovery.sh`, the `sha=$(git rev-parse ... origin/$base ...)` line above the python heredoc, consumed by the `record` branch (`entry.update(... sha=sha)`). Only the `docs` scanner compares `sha`, so only it loses commits. The existing test `test_docs_waits_for_the_base_to_advance` records and then advances, never advancing between scanner launch and record, so it cannot see the gap. No other site stamps a SHA at record time (`grep` of `scripts/`, `pipelines/`, `commands/` finds `record` called only from `pipelines/discovery.md` step 3).

The fix stamps the SHA captured before the scanners launch. The scanner (`agents/discovery.md`) keeps reading the moving `origin/<baseBranch>` for its window; a stamp at or before what it read only makes the next `docs` window overlap commits already scanned, never skip one.

Docs: `pipelines/discovery.md` (the call block and steps 1 and 3), `docs/guide.md` (the `DISC` row)

## Scope

- `scripts/discovery.sh`: add a `base <state dir>` subcommand that prints the SHA `record` would stamp today (the current `origin/<baseBranch>`, falling back to the local base branch) and exits non-zero with nothing printed when none resolves. Like `record`, `base` reads the local ref and does not fetch (only `due` fetches). (respec 1)
- `scripts/discovery.sh`: give `record` an optional `--sha <rev>` argument after the scanner name and before the `key=value` pairs. When given, `<rev>` must resolve to a commit in the code repo, and the value stamped as `sha` is the full commit SHA it resolves to, never the argument text (`due` compares `sha` by exact equality with the full ref SHA, so an abbreviation or ref name stored verbatim would never match). An argument that resolves to no commit exits non-zero and changes no state. Without `--sha`, `record` behaves as today. Update the script's usage header and the usage error texts for both subcommands. (respec 1)
- `pipelines/discovery.md`: step 1 captures the base SHA with `discovery.sh base` once, before launching scanners (the scanners are not given it; a scanner reading past it is safe, since the stamp is then only an earlier bound and the next `docs` run rescans the overlap). Step 3 passes it to `record` as `--sha`. The call block lists `base` and `--sha`. Its statement that `record` "stamps the run time and base SHA" as read at record time becomes untrue. (respec 1)
- `docs/guide.md`: the `DISC` row lists the `discovery.sh` subcommands; add `base`.
- `agents/discovery.md`: unchanged. Its window (`<last SHA>..origin/<baseBranch>` for docs and new debt, the lint-drift scratch at `origin/<baseBranch>`) keeps reading the moving ref, which the Context explains is safe; the search found no statement there that the stamp is the record-time base. (respec 1)
- Tests: add cases to `tests/acceptance/test_discovery.py`. Existing tests keep their assertions; tests of `record` without `--sha` keep the current-ref expectation.

**Out of scope:** giving the scanner a fixed window end (the conservative earlier stamp only causes a later rescan, never a skip); a migration (the `discovery.json` format is unchanged); the `due` fetch.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) Regression test: with `docs` recorded `--sha <S>` where `origin/<baseBranch>` has since advanced past `<S>` (and the code repo's ref updated), `record` stores `<S>`, and after backdating the interval `due` prints `docs`. The test fails at the base.
- [ ] `record` without `--sha` stamps the current `origin/<baseBranch>` as before (existing `test_docs_waits_for_the_base_to_advance` keeps its assertions).
- [ ] `record --sha` with a value that is not a commit in the repo exits non-zero and leaves `discovery.json` unchanged; a test covers it, including that a prior entry is not modified.
- [ ] (respec 1) `record --sha` given an abbreviated SHA or a ref name of a commit stores that commit's full SHA; a test fails if the argument text is stored verbatim.
- [ ] `--sha` combined with `key=value` watermarks stores both; a test fails if the sha argument is stored as a watermark or the watermarks are dropped.
- [ ] (respec 1) `base` prints the SHA of the current local `origin/<baseBranch>` without fetching, and equals what `record` without `--sha` stamps in the same state; a test covers it, including that a commit pushed to the bare origin but not fetched is not printed.
- [ ] (respec 1) `pipelines/discovery.md` and `docs/guide.md` describe `base` and `--sha`, step 1 of `pipelines/discovery.md` says why a scanner reading past the captured SHA is safe, and no doc under `pipelines/` or `docs/` states that `record` stamps the base SHA as of record time (review reads each against the script).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-28

- Underspecified: Scope passed the captured SHA to each scanner as a window end that `agents/discovery.md` has no input for, and `--sha` did not say which value is stored (an abbreviation or ref name would break `due`'s exact compare); `base` did not say it skips the fetch.
- Changed: scanners no longer get the SHA (step 1 only captures it and says why reading past it is safe); `record --sha` stores the full resolved commit SHA, with a new criterion; `base` reads the local ref without fetching; criterion 1 says the test fails at the base.
- Branch work: no branch exists yet; nothing to keep or discard.
