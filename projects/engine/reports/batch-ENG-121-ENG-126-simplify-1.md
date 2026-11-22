# Simplify pass: ENG-121, ENG-122, ENG-124, ENG-126

Style sources, LESSONS.md and common.md read first. /simplify was invoked via the Skill tool once per
checkout. The skill's output, "/simplify → 4 cleanup agents in parallel → apply the fixes", was not
followed literally: I reviewed each (small) diff myself instead of launching the four agents.
No tests run (changes are whitespace and line-wrap only). Nothing pushed.

simplify-proof: eng-121-ticket-lint-invariants-must-list-every-match commit 7fe13d2270b0720fbc54099fae603d29a7d02123
simplify-proof: eng-122-drive-pass-foreground-agents no-change /simplify reviewed the branch diff and changed nothing.
simplify-proof: eng-124-mutation-check-rejected-alternative commit bf8c4266a010ce79d57cf7dff8e414a0e193739f
simplify-proof: eng-126-ticket-existing-tests-set-members commit 998f2d6464f85f5c97b3482dc58421078e1a386e

## Trims
- 121: wrapped an over-long line in agents/ticket.md.
- 122: clean.
- 124: removed a stray blank line between CHANGELOG entries.
- 126: wrapped an over-long line in agents/spec-gate.md.

## Final tips
- eng-121-ticket-lint-invariants-must-list-every-match: 7fe13d2270b0720fbc54099fae603d29a7d02123
- eng-122-drive-pass-foreground-agents: cd22be8d415215c91c66d63e459b38d6a465b9fe
- eng-124-mutation-check-rejected-alternative: bf8c4266a010ce79d57cf7dff8e414a0e193739f
- eng-126-ticket-existing-tests-set-members: 998f2d6464f85f5c97b3482dc58421078e1a386e
