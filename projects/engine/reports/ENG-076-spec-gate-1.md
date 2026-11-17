# ENG-076 spec-gate 1

**Verdict**: READY

Checked at origin/main. Scope places confirmed by grep for "prose":
- `agents/ticket.md` lines 52-61 (Bug bullet).
- `templates/ticket.md` line 55 (comment under Acceptance criteria).
- `agents/review.md` lines 94-97.
- `agents/implementer.md` lines 82-87. Its report-format mention at lines 126-127 only repeats the record, so Scope's "no clause unless it states the rule" is workable.

Other checks:
- `agents/spec-gate.md` item 16 exists with the wording the ticket describes.
- No test references the prose-only wording (tests/ matches only an unrelated fixture).
- No open ticket edits these texts.
- Risk `standard` is right: no `criticalPaths` entry or script is touched.
- Milestone `none` needs no design decision. No Open questions. On merge `none` is valid. No input-validation, contract, or diagram triggers.

**Notes (non-blocking)**
- Refer to spec-gate's "Untested hotspots" item by name in the added clauses. The number 16 goes stale if the list is reordered.
- Criterion 1 says "each of the four texts". The implementer's report-format lines are a fifth mention. Scope covers this, so no change is needed.
