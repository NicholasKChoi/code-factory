# ENG-023 spec-gate 1

**Verdict: NEEDS_SPEC**

Checked at `origin/main`. Both cited lines exist and match the ticket's quotes. `commands/init.md` line 184 is 139 columns. `commands/manage.md` line 758 is 157 columns, and its `No` tail is followed by `blockers → record ...` on line 759. No `init.md:<n>` or `manage.md:<n>` citations exist anywhere in the repo (`git grep` found none). The CHANGELOG has `## Unreleased`. Risk, Invariants, Depends on and On merge are fine for a prose-only rewrap.

## Gaps

1. **Acceptance criteria / Scope - "paragraph" is ambiguous, and the criteria contradict each other in manage.md.**
   - Criterion 1 requires every line of "the two paragraphs named in Context" to be at most 100 columns. Scope says to leave every other over-100 line untouched.
   - The manage.md paragraph (Batch gate item 4) runs from line 757 to about line 768. Line 763 in it is 101 columns (`) true, and rebase the open PRs above it ...`), so criterion 1 cannot hold without editing a line the ticket does not cite.
   - Line 763 follows two oddly broken short lines (`` `tested`. Each ``, then `blocker goes under Needs you with tech-lead's`). An implementer would guess whether to reflow them.
   - Criterion 3 forbids touching any line outside "the paragraphs named in Context", so criterion 3 also depends on this reading.
   - Fix: define the touched region precisely. For example: "the cited line and, only when the rewrap leaves a short tail, the single immediately following line (init.md 184-185; manage.md 758-759). After the change every line in that region is at most 100 columns, and no line outside it changes." Then reword criteria 1 and 3 to that region. Line 759 is exactly 100 columns, so reflowing `No` into it needs a re-break of 759 into 760. State that the reflow may run to the end of the sentence. Equivalently, allow the rewrap to cascade only as far as needed, and require the diff to touch no line that was not needed.

2. **Acceptance criteria - the ticket pins line numbers and column counts (`line 758`, `line 184`, 139 and 157 columns).** The ticket does say it locates lines by content and cites the backlog's numbers as history, so this is minor. Keep the content quotes as the locator and drop the numbers from the criteria. They already are not in the criteria, so this is a Context cleanup only.

3. **Criterion 2 - `git diff -w --word-diff` as the check.**
   - `-w` ignores whitespace, but the word-diff of a pure line-break change can still show nothing even when a word moved across lines. It would not catch a changed word order where the diff presents as equal.
   - Propose: "joining the touched region's lines with single spaces gives the same string before and after". That is a property a reviewer or test can run directly.

## Notes

- The new init.md line 185 (`` `pushState` is true.``) and manage.md line 759 start with a backtick or a letter. Nothing in the rewrap starts a line with a list marker, so the "no list marker" rule is satisfiable. A line starting `blockers →` is fine.
- Be aware that manage.md item 4 continues the same logical sentence into line 759 (`No blockers → record ...`). Reflowing `No` into that line is only a break move, so it is allowed.
- Existing tests: no test asserts line length or these lines (not exhaustively searched). Acceptance tests under `tests/acceptance/` do not need updating.
