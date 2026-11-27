# ENG-162 spec-gate report 2

Verdict: NEEDS_SPEC (one mechanical gap)

ticket-lint: no errors or warnings.

## Gaps

1. Existing tests / Scope (mechanical) - `scripts/allow.sh` is not in Scope. `tests/acceptance/test_allow_coverage.py` scans `commands`, `agents`, `pipelines` and `references` for `${CLAUDE_PLUGIN_ROOT}/scripts/<name>` calls and requires an allow rule for each non-exempt script. `agents/implementer.md` and `agents/review.md` will now call `mutation-items.sh`, so `commands.acceptance` fails without a rule. Scope's line "no existing test depends" is therefore false. Without the rule, headless drive passes would stop for approval on every implementer and review run. Fix: add to Scope an edit to `scripts/allow.sh` that adds `"Bash(bash $scripts/mutation-items.sh *)"` to the base group, next to `tree-record.sh`, and adds the name to the header comment's always-allowed list. Add the matching CHANGELOG wording ("`allow.sh` adds a rule for it; owners re-run `allow.sh`", as the `tree-record.sh` entry does). Correct the Existing tests line to name `test_allow_coverage.py` as the test that depends on it. Add a criterion that `commands.acceptance` passes with the rule present. The existing last criterion partly covers this, but it should name the rule.

## Checks that passed

- Grounded scope: `agents/implementer.md` (Report back Mutation checks bullet, Unit tests section at line 70), `agents/review.md` (Contract "Every item of the checked unit" paragraph, line 92), the `docs/guide.md` GATES row (line 148), `tests/acceptance/test_tree_record.py` and `fixture.py` all exist at `origin/main`.
- The one-entry-per-break wording appears at `agents/implementer.md:145`, `agents/acceptance-test.md:91` and `agents/review.md` (unit paragraph). The ticket names all three. Leaving acceptance-test and `common.md` out of scope is stated and justified, so there is no unlisted rule statement.
- Risk `standard` and size (about 140 LOC) are fine. No diagrams are needed, and `On merge: none` is correct.
- Items 3, 4, 5, 8, 14, 15 and 17 raise no gap. The ticket adds no exception clause.

## Notes (non-blocking)

- The script reads `git diff -U0 <base>` against the working tree, which omits untracked new test files. Say the implementer commits before running it, or that the script includes untracked files, so a new spec file does not drop out silently.
- The move rule ("added line whose trimmed text is also a removed line of the same file") also drops a genuinely new assertion whose text equals a removed one elsewhere in the file. It also does not cover moves across files. Consider stating that limit, or counting multiplicity.
- Criterion 1 pins "the right kind" by language. Item recognition patterns are left to the implementer. That is acceptable, but review will rely on exact output, so the acceptance spec should cover each listed pattern, including `.each` rows, `parametrize`, `subTest` and Go table rows.
