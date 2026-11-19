# ENG-105 implementer report 2

Status: needs_review
Branch: eng-105-next-sh-unbulleted-items, tip 774588a75212adbc3b2b2b1f272ed1a40ee32017
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-105-next-sh-unbulleted-items

Files:
- scripts/next.sh: an item is a line starting with "- "; its tag is the first known tag in parentheses anywhere on that line. The comment above the parse is updated. The header has no leading-only claim.
- tests/acceptance/test_next.py: three new tests. Non-leading tag picks run or debug item (2 rows). Tag on a continuation line or a no-bullet line does not pick (4 rows). Lean reads a non-leading tag (run, and defers debug).
- CHANGELOG.md: Unreleased entry.

Tests: `python3 -m unittest discover -s tests/acceptance -p test_next.py` ran 31 tests, all pass (this is the spec file I edited, not the full suite). `commands.unit` ran 83 tests, OK (21 skipped, discord not installed). Pre-existing tests were not edited.

Doc claims: the comment "the tag is the first known "(...)" anywhere on that line. Continuation lines and lines without a bullet are not items." is true by the `TAG` regex and the `l.startswith("- ")` filter in scripts/next.sh. The CHANGELOG sentence is true by the same code.

Bug regression: I ran no separate scratch checkout. Mutation 1 below swaps the new parse for the base's leading-only match, which is the base logic. It fails the regression tests on the assertions that name the bug, so they fail at base.

Mutation checks (each undone, restored from a copy):
1. Leading-only tag match, i.e. base behavior. Failed: test_tag_after_other_text_in_first_line_counts (both rows), test_lean_reads_a_non_leading_tag.
2. Dropped the `- ` bullet filter. Failed: test_tag_off_the_first_line_or_bullet_is_not_an_item (all 4 rows). The continuation rows fail because the indented line contains the tag.
3. `.strip()` on both the line and the filter. Nothing failed. The mutation changes no behavior the tests claim, because a stripped continuation line would not start with "- " anyway. I treated it as a no-op and made no test change.

Lint: bash -n on all scripts and migrations, py_compile, and shellcheck -S warning on scripts/next.sh passed. Codegen and build are not set.

Invariant check: next.sh now matches manage.md Backlog intake (tag anywhere in the first line). Rules 3 and 5 are unchanged and count each bullet once.

Unverified assumptions added: none.
Out-of-scope findings: none.
