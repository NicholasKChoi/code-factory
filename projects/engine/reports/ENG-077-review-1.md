# ENG-077 review 1

Branch eng-077-next-report-agent-name, tip baacdb3, base origin/main. Full review (not delta mode).

**Verdict: APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

- `report <id> <agent>` exits 2, stderr names the agent, empty stdout for an agent outside the counted form; test covers uppercase and digit and fails without the check: **pass**. `scripts/next.sh:42-43` checks `^[a-z][a-z-]*$`, the same class as the counter at `scripts/next.sh:83`. `test_report_rejects_an_agent_the_counter_never_counts` (test_next.py:166) covers `Review`, `review2`, `-review`, `2fa`, `re_view`, `re view` and asserts returncode 2, empty stdout, and `assertIn(agent, stderr)`. Every one of those inputs exits 0 with a path at the base, so the test fails if the check is removed (the implementer's mutation to `^.*$` also confirmed this).
- A counted-form agent, including a hyphenated one, still prints the next path with the same numbering: **pass**. `test_report_accepts_a_hyphenated_agent_and_numbers_it_as_before` (test_next.py:174) expects `ENG-1-spec-gate-2.md` after `ENG-1-ticket-1.md`. It fails if the check rejects `-`, because `path_of` asserts exit 0. The Python numbering is unchanged.
- Existing `next.sh` tests keep their assertions: **pass**. The diff adds only two tests and edits no existing line in test_next.py.
- The header states the accepted agent form and no longer says that only empty or `/` is rejected: **pass** (next.sh:23-27).
- No INVARIANTS.md regressions: **pass** (see below).

## Chore check

Valid calls behave as before. Only names the counter could never count are now rejected, and the ticket defines exactly this narrowing as the Chore. No pre-existing test assertion changed.

## Invariants touched

- Merging stays gated (`scripts/**`): holds. The diff adds no gh PR call.
- Rules agree across agents: the diff touches no prompt. The callers in `commands/manage.md` (lines 158, 163, 380, 1079) pass `<agent>` placeholders, `research`, and `simplify`, and every file in `agents/` has a lowercase-hyphen name. manage.md:166-167 already handles a non-zero exit (log an `issue:` and do not launch). The rules stay consistent.
- Other invariants: their paths are not touched.

## Correctness

- `[[ $sub != report || $4 =~ ... ]]` short-circuits, so the `gaps` form and the bare pick form never expand `$4` under `set -u`. For `report`, `$#` is 4 or 5 (from the case on line 35), so `$4` is always set.
- The check runs after the empty-or-`/` loop, so an empty agent still gets the older message. Both exit 2.
- Locale: in C.utf8, `é` and `B` do not match `[a-z]`, checked by hand. No other locale is installed here.

## Lint

`commands.lint` exits 0: bash -n, py_compile, and shellcheck -S warning are all clean. shellcheck was present, because no "skipped" line was printed.

## Conventions

- The error line follows the sibling messages at next.sh:40 and :44 (`next.sh: <what>: '<value>'`, exit 2).
- The rejection test loops over a tuple with `subTest`, matching the table style of `test_usage_errors_exit_2_with_empty_stdout` (test_next.py:224). It stays a separate test because it also asserts that stderr names the agent, which that table does not.
- The CHANGELOG Unreleased entry matches the whole branch diff.

## Review checklist (REPO.md)

- Every diff: no REPO.md field or state format changed, so no migration is needed. The CHANGELOG has an entry. No prompt rules changed.
- Scripts: the usage header matches the parsing and exit codes. The change has no git commands and no destructive steps. It does not rely on PATH beyond the existing python3.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no UI.

## Non-blocking notes

- bash `=~` bracket ranges follow the locale, while Python's `[a-z]` is ASCII. In an exotic locale whose collation puts other letters inside `a-z`, such a name would pass the check and the counter would still skip it. That would only bring back the old behavior. `LC_ALL=C` around the check would remove the gap. Agent names are factory-internal, so this is not material.

## Coverage

Files reviewed: `scripts/next.sh` (whole header, argument parsing, the `report`/`gaps` Python), `tests/acceptance/test_next.py` (new tests, helpers, the usage-error table), `CHANGELOG.md`. I also grepped every `next.sh report` caller in `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/`. I ran no acceptance tests, per my role.
