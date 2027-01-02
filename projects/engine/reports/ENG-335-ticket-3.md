# ENG-335 ticket report 3 (Re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-335-triage-cap-digest.md`

## Summary

ENG-335, "Cap open triage questions, file the overflow as one digest, and make `triage.auto` a per-tag map" (component scripts, Feature, M8, risk high). It is about 565 business-logic lines in one unit, and the LOC estimate explains why. It depends on ENG-331 and ENG-332. This re-spec folds in all three gaps from spec-gate-2. Each was a real hole, because the design (C7, C8) leaves it open:

1. **Marker and digest.** Today `board.digest` (`bot/board.py`) hashes the whole bullet text, so inserting `[triage each] ` would change an item's digest. The ticket now has a `bot/board.py` Scope section: `digest` ignores a `[triage each]` marker at the start of the bullet. That one function is what every BACKLOG item digest goes through (`backlog_digest` for `board.py add backlog=`, the `answers.py` helper, `triage.py`), so the fix sits in one place. A bullet without the marker keeps the digest it has at the base, so board items already filed still match. Answer B on a bullet that is already marked leaves it alone. A new criterion (respec 1) covers this: after B, `list` reports the same digest, `add backlog=` records that digest, a later tap tags the bullet, and a test fails if the digest is taken over the marker.
2. **What counts as `gone`.** Only "no untagged item matches the entry's digest" counts as `gone`. Other failures stop the rule: duplicate bullets, or `newticket.replace` returning False. It then returns no detail, so the digest item stays on the board with its answer, and a re-run finishes the remaining entries. A new criterion (respec 1): a test fails if the first run deletes the digest item when one entry's digest is duplicated.
3. **`pipelines/milestone.md` and the other prose sites.** I searched `triage` across `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `templates/` and README. Scope now lists every site that says each item gets a question:
   - the discover rows in standalone, docs and milestone;
   - the NEEDS_DESIGN sentences;
   - milestone.md: the `0 criteria` row and the stage 0 lines;
   - discovery.md steps;
   - the guide's discovery paragraph;
   - the `templates/REPO.md` autoFile comment;
   - the `bot/board.py` header's `backlog` digest sentence.

   The two `references/manage/questions.md` sites were checked and stay true.

From the spec-gate notes, row 4 now also states the tag mapping from recs (`bug` becomes `(standalone bug)`, `chore` becomes `(standalone chore)`). Criteria: the ticket has 17. The two above are new; the rest are unchanged.

Diagrams: the existing component flowchart, unchanged. The new `board.digest` rule is a detail of the board edge and adds no component.

Open questions: none.

Overlap: ENG-331 and ENG-332 also edit `bot/board.py`. Both are already in Depends on, and neither changes `digest`; ENG-332 only refers to "a `board.digest` value", which still holds. ENG-336 depends on this ticket.

## Lint

`ticket-lint.py --graph ... --spec`: 0 errors, 3 warnings. Spec-gate-2 judged the same three and accepted them:
- `sibling-overlap` with ENG-333 on `docs/guide.md`: that file is a REPO.md `hubFiles` entry, so the conflict is mechanical and no Depends on is needed.
- `loc` 560: the estimate gives the one-unit reason (the template, migration, script and prose for the boolean-to-map change cannot land apart).
- `review-only` on the docs-prose criterion: it is about prompt and doc text that no test can run.

An earlier run also warned `sibling-overlap` with ENG-334 on `README.md`. README was only named as a search scope, with no edit, so I reworded that and the warning is gone.

The risk is high, so I skipped the spec-gate self-check; spec-gate runs it.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-335-triage-cap-digest.md
risk: high
questions: 0
