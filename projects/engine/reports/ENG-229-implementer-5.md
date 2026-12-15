# ENG-229 implementer report

- Ticket ENG-229, branch `eng-229-lint-structure-claim-warning`, tip `394f399060e48a85789002a31e70b79a36e32307` (two commits on origin/main 662b422).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-229-lint-structure-claim-warning`

## Files touched
- `scripts/ticket-lint.py`: `STRUCTURE_CLAIMS` pattern table (7 rows, case-insensitive), one `structure-claim` warning per criterion line in `spec_checks`, docstring entry beside `review-only`.
- `agents/ticket.md`: "Criteria describe behavior" bullet extended (a criterion never asserts how code is organized; that goes in Scope).
- `tests/acceptance/test_ticket_lint_spec.py`: four new tests (families table, non-matches, advice text, needs `--spec`).

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_spec.py`: 25 pass. `-p "test_ticket*.py"`: 64 pass. `bot/tests`: 155 ok (61 skipped, discord.py absent locally). No acceptance spec was added in the harness sense; these are the existing lint spec file, run alone.
- Invariants encoded: one warning per line however many phrasings match; each family row matches; `shares a file with` (data) never matches; warning only with `--spec`; exit stays 0; message advice.
- No pre-existing test edited. No pinned engine outputs.

## Doc claims
- ticket-lint.py docstring: "structure-claim warning: an acceptance criterion asserts how code is organized (...)" matches `STRUCTURE_CLAIMS`; "`shares a file with` describes data and does not match" is true: the row requires `shares the` + code noun (test `test_structure_claim_ignores_observable_behavior_and_data_sharing`).
- ticket.md: "A criterion never asserts how code is organized (a helper is shared, a module imports or avoids another); that goes in Scope, and the criterion states what a test observes because of it." Review-checked prose.

## Bug ticket
- Regression: `test_structure_claim_warns_once_per_criterion_for_each_family` (and the advice test), run against base 662b422 in scratch `regress-ENG-229` with the new test file copied in: `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_spec.py -k structure_claim`. It fails on `AssertionError: 0 != 1` (the `out.count("warning: structure-claim") == 1` assertion, :182) for the 16 phrasing rows, e.g. `a test fails if the folding is not shared with normalizeName`, and the advice test fails with `'describes how code is organized' not found in ''`. Scratch removed.

## Mutation checks
`mutation-items.sh` line: `at af41c6c797b3643d3a016b057cd83b3918a6f8bc 17d1a04f2ced53d7`. Final run at tip: `at 394f399060e48a85789002a31e70b79a36e32307 d7bcef986b5ba4de`; the hash differs because one row was added to the families table after the first run, so the affected rows were rebuilt and re-run (re.I and per-line rows). Line numbers below are at the final tip (test file lines 169-200).

All breaks ran in scratch `mutate-ENG-229`, test file `-k structure_claim`, reset between breaks. `tree-record.sh` of the task checkout before and after: status empty, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). Provisioning: none needed (stdlib python only).

| Item (test file) | Break in ticket-lint.py | Failing assertion |
|---|---|---|
| :169 test families / :179 rows, claim "is/are shared with/between" | drop row 1 regex | :182 (rows `the helper is shared with`, `are shared between`) |
| row "not shared" | drop row 2 | :182 `the folding is not shared` |
| row "shares the X with/of" | drop row 3; also drop `logic` from code nouns | :182 `shares the same helper with`, `shares the logic of` |
| row "imports no" | drop row 4 | :182 |
| rows "does not / doesn't / do not / don't import" | drop row 5 | :182 (all four rows) |
| row "never imports" | drop row 6 | :182 |
| rows "through a private/shared helper" | drop row 7 | :182 |
| claim "case-insensitive" (row `THE HELPER IS SHARED WITH`) | `re.compile(p)` without `re.I` | :182 |
| claim "one warning per line" / :182 (rows with two phrasings) | report once per matching regex (rejected alternative) | :182 |
| :181 `code == 0` / claim "exit 0" | rep without `warn=True` | :181 |
| :183 line position | report at `n + 1` | :183 |
| :185 test / :191 row / :192 assertion (claim "shares a file with is data") | widen row 3 to `shares (the\|an?) ... \w+ (with\|of)` | :192 (`a sibling ticket that shares a file with...`, `it shares a file with...`) |
| :194 test, :196, :197 | change each message half | :196, :197 |
| :199 test / :200 claim "needs --spec" | run `spec_checks` without `--spec` | :200 |

The non-match rows other than `shares a file with` (outputs agree, module loads while import throws, `share the same file`) are spot guards for criterion 3's named observable-behavior text; no break of the current table fails them specifically.

## Codegen, build, lint
No codegen or build set. Lint: `py_compile`, `test_allow_coverage.py` (19 ok), `migration-check.sh` ran clean; shellcheck steps are untouched by this diff and were not run separately.

## Invariant check
Rules agree across agents: ticket.md and the lint rule state the same prohibition; spec-gate unchanged. Merging stays gated and plugin paths stay portable: untouched.

## Unverified assumptions added
none

## Defects fixed in added code
A mutation showed the case-insensitive claim was unpinned (the row also contained a lowercase phrasing); added an all-caps row.

## Out-of-scope findings
none

## Verdict
verdict: needs_review
tip: 394f399060e48a85789002a31e70b79a36e32307
