# ENG-081 review 6

- Branch: eng-081-mutation-check-tables-and-assertions, tip 633d561c50908c0487e48609a4471ea2f332de1f. Delta mode, text-only rework: `git diff 3b617ff 633d561`.

**Verdict: APPROVE**

## Blocking findings

None.

## Delta check

- The diff touches only `references/common.md` (2 insertions, 1 deletion). Nothing else changed.
- The Required fix landed verbatim (the text is only re-wrapped across two lines): "A mutation check covers each table row, each case a test's name claims, and each assertion, not the whole test: a row or claimed case that no break can fail is dead and is rewritten or deleted, and an assertion no break can fail is deleted."
- Facts kept: covers each table row, each claimed case, each assertion; not the whole test; dead units are named dead; an assertion no break can fail is deleted. The defect is fixed: a dead row or claimed case is "rewritten or deleted", which matches the implementer and acceptance-test paragraphs.

## Acceptance criteria

- The common.md criterion (agrees with the implementer wording) now passes.
- The other criteria were passed in review 4 and are untouched by this delta.

## Invariants

- Rules agree across agents: holds now.

## Notes

None. Bot: no `reviewBot` block. Coverage: the delta diff only.
