# ENG-262 spec gate

Lint: 0 errors. Warnings judged: sibling-overlap with ENG-263 is spurious (ENG-263 edits `docs/guide.md`; ENG-262 only searches README.md and edits `commands/manage.md`, which ENG-263 does not touch). review-only on criteria 1 and 2 is acceptable (prompt text no test can run).

Checked: `scripts/verdict.py` WORDS lists ten agents including babysitter and rebase; `references/common.md` lines 287-298 and `commands/manage.md` line 743 say eight and omit them; `scripts/verdict.py` line 2 says "gate agent". `commands/manage.md` is 51522 bytes at base. `references/manage/prs.md` line 183 (`continue rebase`) and `scripts/babysit.py` line 41 (`unparsed`) exist as the ticket says.

Notes:
- common.md line 298 ("Other agents write no block, and only the missing-output rule applies to them") is also stale once the two are named; Scope item 1 covers the bullet, so keep it in the edit.
- `commands/upgrade.md:70` ("every gate agent's verdict check") is generic and needs no change.

## Spec gaps
- Scope 3 / criterion 5 - the search record claims the only other site is the `scripts/verdict.py` header, but `commands/manage.md` line ~202 ("Route a gate agent's return (spec-gate, ticket, implementer, docs, review, acceptance-test, suite, tech-lead) by its report's `## Verdict` block ... Route every other agent by its summary") also lists the original eight as the verdict-block agents and routes babysitter and rebase by summary; an implementer would miss it or guess whether routing changes - fix: add that sentence of `commands/manage.md` to Scope as a site to edit, worded size-neutrally (point at `scripts/verdict.py` WORDS, no routing change), and name it in criteria 3 and 5 [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
