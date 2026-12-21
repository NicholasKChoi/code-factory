# ENG-260 review 4

Branch `eng-260-checks-evidence-head-length`, tip `82a4b1c24e858ded25050105dd20cf221164cf2e`, base `origin/main` 8756e9e (merge base equals origin/main; ENG-252 already on main). Full review (first review of this ticket). Diff: `scripts/checks-evidence.sh` (1 line), `tests/acceptance/test_checks_evidence.py` (+22 lines, one new test).

## Blocking findings

None.

## Acceptance criteria

1. Regression test sets a 64-digit head; asserts exit 1, "no current head", no `ci-wait.sh`/`pr checks` call, no `qualified at`; fails at base - **pass**. `test_head_length_matches_what_merge_accepts` row "64 digits" (test_checks_evidence.py:166) asserts exit 1 (:174), `"pr checks" in gh_calls() == False` (:175), "no current head" (:179), no "qualified at" (:180). The absence of `pr checks` with exit 1 also rules out a ci-wait.sh run: ci-wait.sh's first gh call is `pr checks` (scripts/ci-wait.sh:91), and its only pre-gh exits (2, 5) would change the exit code. Base record: implementer-3 "Bug regression at base", rows 41 and 64 failed at :174 with `0 != 1 : #12: qualified at aaaa... (checks passed)` - the assertion that names the bug (the head proceeds and qualifies).
2. 41-digit head declined the same way; 7 and 40 still qualify (boundary rows of the same table) - **pass**. Rows at :163-166; qualified rows go through `assert_pin(..., True)` and require a `pr checks` call; mutation rows `{8,40}`, `{7,39}`, `{7,41}` each fail at :174.
3. Pre-existing tests keep their assertions - **pass**. The diff only adds lines to the test file; no pre-existing line changed.
4. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- Merging stays gated (Paths `scripts/**`): holds. The change only narrows which heads proceed; no gh pr create/ready/merge added. Traced the no-head output into `scripts/automerge.py:183` (`code == 1 and "no current head" in line` -> no-head decline); the decline carries the recorded head, never the 64-digit current head, and the detail ends in `')`, not ` head <hex>`, so the declines.py `_HEX` rejection the ticket's Context describes no longer arises.
- Rules agree across agents: holds. `commands/manage.md:1363` states exit 1 as "no current head", unchanged and still true; no prompt, doc, or script states a 64 limit (grep for `7,64`, `7-64`, `64 hex`). The head width now equals `merge.sh:141/147/153`, `rebase.sh:112/114`, `babysit-start.sh:81`.
- State upgrades / No owner answer lost / Plugin paths portable: paths not touched.

## spec-checklist

Contracts, Scope, Naming: hold (no new names; Out of scope - other scripts, merge.sh, declines.py, ci-wait.sh - untouched). "No new gh pr create, ready, or merge call" (scripts/**): holds. Other items' paths not touched. No open question answered with a constant (ticket has none; 40 is GitHub's SHA-1 length and the sibling scripts' bound).

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-260-implementer-3.md` printed nothing, exit 0 (every item has an item row; hash current). By reading: each failing `file:line` is the item's own assertion; the claim rows cover the name's claims (7 and 40 qualify, 41 and 64 declined with "no current head") with the realistic alternatives (base regex `{7,64}`, `{7,41}`, `{7,39}`, `{8,40}`); the Bug mutation reproduces the base behavior. No code changed after the record (single commit at the reviewed tip).

## Linter

`commands.lint` run in the review scratch: exit 0 (bash -n, py_compile, shellcheck -S warning, test_allow_coverage 19 OK, test_load_budget 4 OK, migration-check).

## Bot reconciliation

REPO.md has no `reviewBot` block; section skipped.

## Conventions

The new test follows the table-plus-`subTest` loop of `test_decisions` (test_checks_evidence.py:85-121) and `test_8_failed_or_empty_gh_pr_view_fails_closed` (:184-191): same `self.calls` reset, `stub_gh`, `evidence`, `gh_calls()` and `assert_pin` helpers; no reimplemented helper. Regex style matches `merge.sh:141`. No comment added.

## Correctness

The one-line regex change is anchored (`^...$`) and the bound is inclusive at 40, matching the consumers. No resource, cleanup, or error path changed. REPO.md Review checklist: Every diff items - no REPO.md field or format change, no plugin path references; Scripts section - header does not state the length (still true), exit codes unchanged, no git or destructive step touched.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- Process: implementer-3 ran the base regression by `git stash -- scripts/checks-evidence.sh` in the task checkout. common.md (Checkouts: never bare `git stash`; Tests: base and mutation runs use a scratch) points to a scratch for this. No effect on the branch (tip and tree clean), so no finding.

## Coverage

Reviewed: `scripts/checks-evidence.sh` (whole file), `tests/acceptance/test_checks_evidence.py` (whole file), `scripts/ci-wait.sh` gh calls, `scripts/automerge.py` no-head handling, `commands/manage.md:1363`, sibling head regexes in merge.sh, rebase.sh, babysit-start.sh. No acceptance tests run (by rule). LSP not used (bash/python, no symbol changes).

## Verdict
verdict: APPROVE
tip: 82a4b1c24e858ded25050105dd20cf221164cf2e
