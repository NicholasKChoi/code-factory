# ENG-163 implementer report

Ticket ENG-163, branch eng-163-lint-review-only-criteria, tip 88c4da72ca9cd9ba7f80795559ced72ea8027bd4, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-163-lint-review-only-criteria. Status: needs_review.

## Files
- scripts/ticket-lint.py: `review-only` warning in `spec_checks`, plus header rule entry.
- agents/ticket.md: one bullet in the "Criteria hold whatever merges first" group.
- tests/acceptance/test_ticket_lint_spec.py: three new tests (phrasing table, no-warn table, no `--spec`).
- CHANGELOG.md: Unreleased entry.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_spec.py`: 20 pass (single-file run of the edited spec).
- `python3 -m unittest discover -s bot/tests`: 113 ran, OK, 36 skipped (discord missing).
- Invariants encoded: each phrasing family (any case) warns exactly once and exit is 0; mentions of review that are not proof do not warn; no warning without `--spec`.
- No pre-existing test edited.

## Doc claims
- ticket-lint.py header: "review-only    warning: an acceptance criterion says a reviewer reading proves it ..." matches the regex in `spec_checks`.
- agents/ticket.md: "A criterion is proven by a test, the build, the typecheck, or lint, never by a reviewer reading the diff. A claim that code is absent becomes the behavior that would differ if it were present, with a test that fails then." This is a rule stated for the ticket agent, and no code backs it.
- CHANGELOG entry describes the warning and the rule.

## Mutation checks
These ran in the `mutate-ENG-163` scratch, which holds the committed branch, so no copy-in was needed. The scratch needed no provisioning because the code is stdlib only. `tree-record.sh` on the task checkout taken before and after gave the same output (empty status listing, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f). Each file was reset with `git checkout --` and `git diff --exit-code` was clean. The scratch was removed.
All breaks were in scripts/ticket-lint.py, in the review-only regex or its `rep` call:
- A, regex replaced by `(?!x)x` (rule removed): all 7 rows of test_review_only_criteria_warn_per_phrasing failed.
- B, only `checked by review` (a single phrasing): the reviewer confirms/checks/reads rows and the by-reading rows failed.
- C, any `review` word (the widened pattern): both rows of test_review_mention_without_review_proof_does_not_warn failed.
- D, case-sensitive pattern: the "Checked By Review", "REVIEW READS", and "By Reading The Code" rows failed.
- E, `rep` emitted twice: the `count == 1` assertion failed in the phrasing test.
- F, the rule also runs without `--spec`: test_review_only_needs_spec failed.

## Build, lint, codegen
No codegen or build is set. The lint command's py_compile step passed. shellcheck was not part of what I ran, and no shell files changed.

## Invariant check
Upheld. The exit code is unchanged because the rule is warning-only, the other agents are untouched, and no plugin path was added.

## Unverified assumptions added
None.

## Out-of-scope findings
CHANGELOG.md already holds two near-duplicate entries each for `verdict.py` and `question-bot.sh start --only`. They were present at the base.
