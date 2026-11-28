# ENG-169: Name run-pass.py's run log with seconds, no-clobber, and a counter suffix

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated (Paths `scripts/**`; the change touches no `gh` call); Rules agree across agents and Plugin paths stay portable (the Run log rule in `commands/manage.md` is the reference; this ticket does not edit it)
- **Unverified assumptions**: none
- **LOC estimate**: 15 (`scripts/run-pass.py` `mark_dirty` plus the docstring line)
- **Depends on**: none
- **On merge**: none
- **Source**: discovery docs 2026-11-28, `discovery/docs-2026-11-28-1.md`; BACKLOG.md item on the run-pass log name

## Context

`scripts/run-pass.py` `mark_dirty` names the run log `run-<YYYYMMDD-HHMM>.md` (minute resolution, opened in append mode), while `commands/manage.md` Run log requires `run-YYYYMMDD-HHMMSS.md`, created no-clobber, with a `_NN` suffix when the name is taken. Two passes that start in the same minute would append into one log; `run-pass.py` is not wired in yet, so nothing breaks today. The tests in `tests/acceptance/test_run_pass.py` check the log's content but not its name (`run_logs()` only filters on the `run-` prefix), so the mismatch went unseen.

Docs: `commands/manage.md` Run log

## Scope

- `scripts/run-pass.py` `mark_dirty`: build the name with seconds and create the file no-clobber (exclusive create), so an existing log is never written into. When the name is taken, add a two-digit counter suffix (`run-<time>_01.md`, then `_02`, ...) that sorts after the plain name and before the next second's, the same rule `commands/manage.md` Run log states. Past `_99` the pass fails as a driver error before the first change (the existing `DriverError` path), not by overwriting. The `touched` set and the later reads of `self.log_path` keep working with the chosen name.
- `scripts/run-pass.py` header docstring (the "Run log reports/run-<YYYYMMDD-HHMM>.md" line): state the seconds name, the no-clobber creation, and the `_NN` suffix.
- Readers of run logs (`scripts/merge.sh`, `scripts/stale-body.sh`, `scripts/checks-evidence.sh`) glob `run-*.md` in name order; no change needed, and a test need not cover them.
- Tests in `tests/acceptance/test_run_pass.py`: add cases for the name. Existing tests keep their assertions (they find the log by `run-` prefix).

**Out of scope:** the manager's resume-the-latest-log rule, `commands/manage.md` wording (already correct), wiring `run-pass.py` into a pipeline, other scripts' log names.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A run-pass pass that changes a row creates `reports/run-YYYYMMDD-HHMMSS.md` (seconds in the name); a test fails at the base, where the name has no seconds.
- [ ] When a log of the plain name already exists, the new pass leaves it unchanged and writes to the `_01` suffixed name; with `_01` taken as well, to `_02`. A test covers both cases and fails at the base, where the existing log is appended to.
- [ ] A name sorts after the plain name and before the next second's name (a test compares the sorted order of a plain, a suffixed, and a next-second name from the same builder).
- [ ] With the plain name and every `_01` to `_99` suffix taken, the pass exits with a driver error and nothing is overwritten (a test covers it).
- [ ] The header docstring of `scripts/run-pass.py` describes the same name, no-clobber creation, and suffix rule as `commands/manage.md` Run log.
- [ ] Pre-existing tests keep their assertions; `python3 -m unittest discover -s tests/acceptance` passes
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-28 (review, text)

Findings:
- `CHANGELOG.md` (## Unreleased): no entry for this change (review-3, `(text)`).

Required fixes:
- [x] Add this bullet to `## Unreleased` in `CHANGELOG.md`: "`scripts/run-pass.py` names its run log `run-YYYYMMDD-HHMMSS.md` (seconds) and creates it no-clobber, so two passes that start in the same minute no longer append into one log. When the name is taken it adds a two-digit counter suffix (`_01` to `_99`, sorting after the plain name and before the next second's), the rule `commands/manage.md` Run log states; past `_99` the pass fails as a driver error before its first change and overwrites nothing."
