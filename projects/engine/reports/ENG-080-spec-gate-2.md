# ENG-080 spec gate (report 2)

**Verdict: NEEDS_SPEC**

## Gaps

1. **Invariants** - The field says `none`, but INVARIANTS.md "Rules agree across agents" has `Paths: agents/**, commands/**, pipelines/**, references/**`. The ticket edits exactly those paths and changes a rule stated in several places. An implementer could update one restatement and leave another. Fix: set `Invariants: Rules agree across agents` and add a criterion that every statement of the cover test agrees with the Backlog intake rule.

2. **Grounded scope / Docs** - The grep in Scope ("already covers") misses `agents/discovery.md` line 15: "read BACKLOG.md, the open tickets' titles ... and every QUESTIONS.md first, and skip anything they already cover". This is a prose cover test, titles only, against bullets, tickets and QUESTIONS.md, so it contradicts the new file+symbol rule. The literal phrase "already covers" (with the s) does not match "already cover". The acceptance criterion 3 search has the same blind spot. Fix: list `agents/discovery.md` in Scope and make it point at the Backlog intake match rule. Say that the grep covers "already cover" and "covers it". State whether QUESTIONS.md entries stay a separate skip source for the discovery agent. The match rule names bullets, tickets and board items only.

3. **Testable criteria / ambiguity in the match rule** - "A finding that names only a file matches an item only when that item also names no other symbol in the file" leaves cases undefined:
   - The finding names a symbol, and the existing item names only the file.
   - The finding names a file only, and the existing item names the file plus a symbol. The text implies it is filed, but this is not stated.
   - A finding or item names several symbols.
   - Which text of an open ticket or board item is compared (title, body, Scope).
   
   An implementer would guess. Fix: state a table of cases. For example, a match requires the same file and at least one shared symbol. A file-only finding matches only an item that is itself file-only. A symbol finding against a file-only item is not a match and gets filed. Compared text is the bullet, the ticket's Scope and title, and the board item body.

4. **Testable criteria** - Criterion 1 says "wording or title similarity alone is not a match". This is fine. Criterion 2 repeats the file-only rule, so it inherits gap 3. Fix: after the rule is made precise, state the outcome of each row in the criterion.

## Notes

- Risk `low` and LOC 20 are fine. No migration is needed (no REPO.md or state format change). The CHANGELOG criterion is fine. The criterion that existing tests keep passing is OK: no test under `tests/acceptance` or `bot/tests` asserts on intake wording (I grepped for BACKLOG; the hits only write fixtures).
- `pipelines/discovery.md` step 2 (line 37-38) and `commands/manage.md` line 214-217 exist as described. `pipelines/retro.md` step 3 only points at Backlog intake, so it is left alone as the ticket says.
- Consider stating that the "add evidence to the existing bullet" edit applies to BACKLOG.md bullets only. A ticket or board item is not edited by intake.
