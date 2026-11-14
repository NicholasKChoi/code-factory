# ENG-001 review 2 (delta)

- Branch eng-001-acceptance-harness-fixture, base main. Delta mode: reviewed `025c7562..19fa5e5d` (one commit, 19fa5e5 "Harness test uses a neutral row id; changelog names the env vars it unsets") against the three Required fixes in the ticket's `## Rework 1`. Review 1 bounced the previous tip, so this pass checks that each fix landed verbatim and that the delta touches nothing else.
- **Verdict: APPROVE**

## Blocking findings

None.

## Required fixes (Rework 1)

| Fix | Landed | Evidence |
|-----|--------|----------|
| Use `id="T-1"` and `branch="t-1-x"` in the `add_row` call and its `get`/`assertIn` lines | yes | `tests/acceptance/test_fixture.py:129-132`: `add_row(id="T-1", title="t", branch="t-1-x", status="in_progress")`, `get "T-1"`, `assertIn("branch=t-1-x", out)`. The `status=in_progress` assertion is unchanged. |
| Replace the CHANGELOG entry with review 1's exact replacement text | yes, verbatim | `CHANGELOG.md:5-10` matches the quoted text in ENG-001-review-1.md word for word (the line breaks differ only in the reflow of the last two lines). It keeps every listed fact: the unittest harness in tests/acceptance; the scratch code repo, bare origin, and state repo in a temp dir; the isolated env; the stub `gh`; the private git config; the first cases `test_init_state.py` and `test_locate.py`; the run command. It names exactly the four variables `fixture.py` unsets. |
| Delete the vacuous assertion at `test_fixture.py:35` and keep the real check | yes | The `assertNotEqual(LEAKED["CODE_FACTORY_DIR"], "")` line is gone. The locate.sh check and the `[][][]` probe at `test_fixture.py:35-39` are unchanged. |

The delta touches only `CHANGELOG.md` and `tests/acceptance/test_fixture.py`, and only those lines. Nothing else changed.

## Acceptance criteria

Review 1 found criteria 1-4, 6-8, 11 and 12 passing. The delta does not touch those criteria's code, so they stand.

| # | criterion | verdict | evidence |
|---|-----------|---------|----------|
| 5 | add_row / legacy_worktree pinned; raise without state | pass | The behavior is unchanged from review 1, and the test now uses the neutral id `T-1`. |
| 9 | CHANGELOG Unreleased entry | pass | The entry is now accurate (fix 2). |
| 10 | No ticket/invariant/milestone ids; common.md Tests | pass | A grep of `tests/` for `ENG-[0-9]`, `eng-0`, `M1`, `INV-` and "invariant" finds nothing. The only CHANGELOG hits are in older entries outside this diff. The literal-only assertion is removed. |
| 11 | bash -n and py_compile including tests/acceptance | pass | Re-ran at the new tip with `tests/acceptance/*.py` added to the lint command: LINT_OK. |
| 1 | harness run recorded | pass | Implementer report 2 records "Ran 28, OK (exit 0)" at the new tip. Review did not rerun it. |

## Test bar (whole-branch test files)

The delta changes test assertions only by deleting the literal-only one and renaming the id. No test was weakened. `test_parent_factory_vars_do_not_leak` can still fail: with the pop at `fixture.py:37-38` removed, `locate.sh` prints `/leaked/dir` instead of `<code>/.claude/code-factory`.

## Invariants touched

The delta changes only test data and changelog prose. Every invariant review 1 found holding still holds (State upgrades are never skipped; Merging stays gated; the others are not touched).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

Review 1's notes still apply and none are new: the two legacy locate tests could form a table; `GIT_DIR`/`GIT_INDEX_FILE`/`GIT_WORK_TREE` inheritance needs future hardening; the template line's comment is dropped.

## Coverage

- Reviewed: the full delta diff (2 files), plus the surrounding test code in `test_fixture.py:25-45,126-135`.
- Lint: run clean at 19fa5e5.
- Not run: the harness (acceptance-test owns it; the implementer's record is the check).
- UI inspection: not applicable (`commands.preview` empty, no UI).
