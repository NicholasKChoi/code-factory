# ENG-260 implementer report

- Ticket ENG-260, branch `eng-260-checks-evidence-head-length`, tip `82a4b1c24e858ded25050105dd20cf221164cf2e`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-260-checks-evidence-head-length`. Base `origin/main` 8756e9e.

## Files
- `scripts/checks-evidence.sh`: head regex `{7,64}` -> `{7,40}` (line 47). Header does not state the length; unchanged.
- `tests/acceptance/test_checks_evidence.py`: new `test_head_length_matches_what_merge_accepts` (table: 7, 40, 41, 64 digits).

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_checks_evidence.py` (single-file command; no acceptanceSetup set): 12 tests OK. Also test_allow_coverage.py and test_load_budget.py OK; `bot/tests` OK (63 skipped, discord.py absent locally).
- Invariants encoded: 7 and 40 digit heads qualify; 41 and 64 digit heads exit 1 with "no current head", no `pr checks` call, no `qualified at` line.
- Pre-existing tests edited: none.
- Pinned outputs: none.

## Bug regression at base
Test `test_head_length_matches_what_merge_accepts` run with the script reverted to base (in the task checkout via a temporary `git stash -- scripts/checks-evidence.sh`, popped immediately; not a separate regress scratch). Failed at base on rows 41 and 64: `AssertionError: 0 != 1 : #12: qualified at aaaa... (checks passed)` (line 174 returncode assertion).

## Doc claims
None added or changed.

## Mutation checks
`mutation-items.sh` line: `at 8756e9eda7509c8bedd30b50b4870bc030b3cd19 83c9c0d8fec65673`

Checks ran in scratch `mutate-ENG-260` (created from the committed branch, no provisioning needed: stdlib python only); each break reset with `git checkout -- <file>` and `git diff --exit-code`. tree-record before (taken pre-commit): status ` M scripts/checks-evidence.sh`, ` M tests/acceptance/test_checks_evidence.py`, hash 8eb26e11...; after (task checkout, post-commit, clean): empty status, hash 6d9b3f28.... They differ only because I committed between the two; the task checkout was not edited by the checks.

| item | break | alternative | failing line |
|---|---|---|---|
| tests/acceptance/test_checks_evidence.py:160 | checks-evidence.sh:47 `{7,64}` (base regex) | the base behavior | tests/acceptance/test_checks_evidence.py:174 |
| claim tests/acceptance/test_checks_evidence.py:160 a 7-digit head qualifies | checks-evidence.sh:47 `{8,40}` | | tests/acceptance/test_checks_evidence.py:174 |
| claim tests/acceptance/test_checks_evidence.py:160 a 40-digit head qualifies | checks-evidence.sh:47 `{7,39}` | | tests/acceptance/test_checks_evidence.py:174 |
| claim tests/acceptance/test_checks_evidence.py:160 a 41-digit head is declined | checks-evidence.sh:47 `{7,41}` | | tests/acceptance/test_checks_evidence.py:174 |
| claim tests/acceptance/test_checks_evidence.py:160 a 64-digit head is declined with "no current head" | checks-evidence.sh:47 `{7,64}`; and message text changed to "bad head" | the base regex | tests/acceptance/test_checks_evidence.py:174, :179 |
| tests/acceptance/test_checks_evidence.py:169 | `{8,40}`, `{7,39}`, `{7,41}`, `{7,64}` (one per row) | | tests/acceptance/test_checks_evidence.py:174 |
| tests/acceptance/test_checks_evidence.py:174 | checks-evidence.sh:47 `{7,64}` | | tests/acceptance/test_checks_evidence.py:174 |
| tests/acceptance/test_checks_evidence.py:175 | no-head branch also calls `gh pr checks` before `exit 1` | | tests/acceptance/test_checks_evidence.py:175 |
| tests/acceptance/test_checks_evidence.py:177 | success line `qualified at` -> `ok at` | | tests/acceptance/test_checks_evidence.py:177 |
| tests/acceptance/test_checks_evidence.py:179 | "no current head" -> "bad head" | | tests/acceptance/test_checks_evidence.py:179 |
| tests/acceptance/test_checks_evidence.py:180 | no-head message contains `qualified at` | | tests/acceptance/test_checks_evidence.py:180 |

## Codegen/build/lint
No codegen or build. Lint pieces run: `bash -n`, `shellcheck -S warning` on the script, py_compile, test_allow_coverage, test_load_budget all clean; migration-check not applicable (no REPO.md/state change).

## Invariant check
Merging stays gated: the narrowed regex only declines more; head width now equals merge.sh. Rules agree: manage.md cites the `no-head` exit, unchanged.

## Unverified assumptions added
None.

## Defects fixed / out-of-scope
None beyond the ticket.

## Verdict
verdict: needs_review
tip: 82a4b1c24e858ded25050105dd20cf221164cf2e
