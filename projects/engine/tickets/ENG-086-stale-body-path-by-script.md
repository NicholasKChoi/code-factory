# ENG-086: Number tech-lead's stale-body files with the report counter script

- **Type**: Bug
- **Component**: agents
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/tech-lead.md` stale-body save rule and `commands/manage.md` Stale PR body describe one file name format)
- **Unverified assumptions**: none
- **LOC estimate**: 15 (agents/tech-lead.md prose; a small table row set in one acceptance test)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #76; $FACTORY_DIR/discovery/standalone-2026-11-17-5.md item 1

## Context

Issue #76 (reports overwritten because the manager picked `n` by hand) is already fixed at `origin/main` for every manager-launched report: `scripts/next.sh <PROJECT_DIR> report <id> <agent> [count]` prints the next path on one counter per id, `commands/manage.md` Files requires it ("Never pick `n` by hand"), covers parallel launches of one id and one agent with the count form, stops launches on a failed call, and `tests/acceptance/test_next.py` and `test_manage_next_calls.py` pin it. The suggested `report-path.sh` that also creates the file is not needed: `next.sh report` creates nothing by design, and the manager rule (one call right before each launch) covers the race. One by-hand allocation remains: `agents/tech-lead.md`, the failed-PATCH save under "Before reporting, rewrite the body of each update PR", tells tech-lead to save the body to `$PROJECT_DIR/reports/pr-<PR number>-stale-body-<k>.md` with `<k>` "the next free number (never overwrite)". That is the same by-hand rule that failed in #76, and a stale-body file the owner has not yet resolved is an open board item, so an overwrite loses the older body. The change is prose plus one acceptance test.

## Scope

- `agents/tech-lead.md`, the failed-PATCH save: replace the hand-picked `<k>` with the path `bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" report pr-<PR number> stale-body` prints (id `pr-<PR number>`, agent `stale-body`; the name matches the counter's `<id>-<kind>-<n>.md` form). State what tech-lead does when that call exits non-zero or prints no path: it writes no file and reports the failed PATCH with the call's exit, rather than guessing a name. Scope names no wording.
- `commands/manage.md` Stale PR body, Batch gate, and `references/` or `docs/` text that describe `<k>` as a per-PR sequence or as chosen by tech-lead: grep `stale-body` and fix each statement the shared counter makes untrue (`<k>` is now a counter shared with the PR's other reports, so it need not start at 1 or be consecutive). Readers that glob `reports/pr-*-stale-body-*.md` are unaffected.
- `tests/acceptance/test_manage_next_calls.py`: add the case for this rule following the file's table-of-required-text pattern, extended to read `agents/tech-lead.md` (or a sibling test file in the same style), so a tech-lead prompt that goes back to a hand-picked `<k>` fails.
- `CHANGELOG.md`: an entry under `## Unreleased`.

**Out of scope:** `scripts/report-path.sh` and any change to `next.sh` (it already counts every kind of one id, including `stale-body`); creating the file empty at allocation time; the manager's launch-prompt wording in Files; other agents' report paths (every other agent receives its path from the manager).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A test fails at the base: it asserts `agents/tech-lead.md` takes the stale-body path from the `next.sh ... report pr-<PR number> stale-body` call and does not hold the "next free number" rule; it passes after the change.
- [ ] A test case covers the moved-text break: the required call text placed in another section of `agents/tech-lead.md` is reported missing (as `test_an_item_moved_to_another_section_is_missing` does for manage.md), so deleting the call from the failed-PATCH step fails the test.
- [ ] `agents/tech-lead.md` states what happens when the call fails (no file written, the failed PATCH reported with the exit); a test or the section check pins that statement.
- [ ] No doc under `agents/`, `commands/`, `references/`, `docs/`, or `README.md` says tech-lead picks the stale-body `<k>`, or that `<k>` counts per PR from 1.
- [ ] Pre-existing tests in `tests/acceptance/` keep their assertions.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry that states what the change does.
- [ ] No INVARIANTS.md regressions

## Open questions

none
