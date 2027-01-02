# ENG-335 spec-gate report 2

Read at `origin/main`. Lint: 3 warnings, 0 errors. I judged each warning:
- `sibling-overlap` with ENG-333 on `docs/guide.md` is a hub file, so the conflict is mechanical. Fine.
- `loc` 560 is explained (the REPO.md boolean-to-map change cannot land in parts). Fine.
- `review-only` on the docs criterion applies to prose, which a reviewer may confirm. Fine.

Checked and fine:
- The scope files exist: `answers.py`, `backlog.py`, `bot/board.py` (`free`, `digest`), `templates/REPO.md` (`triage:` at line 102, `stateVersion: 24`), and `migrations/024`. `triage.py` is new. ENG-331 (`item_class`) and ENG-332 (`DIGEST_MAX`, the `digest` field) are declared dependencies.
- The risk is `high`, which is correct.
- Every decision-table row has a test, and the lock-failure order is tested.
- The `tag()` regex reads only the tag words, so `[triage each]` does not change the tag. The ticket correctly has no criterion for that.
- `intake.md` is 7625 bytes against a cap of 8500, so the rewrite must net at most +875 bytes. It is feasible, but tight.

Notes:
- The recs `tag` values `bug` and `chore` differ from the strings `answers.py` writes (`standalone bug`, `standalone chore`). "Exactly as an answers.py tap writes it" implies the mapping. Saying so in Scope would save the implementer a guess.
- `pipelines/discovery.md:45,65` and `docs/guide.md:215` also say items "get a triage question". They are accurate enough, but re-read them while editing.

## Spec gaps

- Scope `answers.py` digest rule (label B) and `triage.py list` `board=` - `board.digest(text)` hashes the whole bullet text, so inserting `[triage each] ` changes the item's digest. The ticket does not say whether a marked bullet's digest is taken with or without the marker. The choice decides three things: whether an existing board question's `backlog:` digest still matches (`board=`, row 3 `left`), whether a re-run of B counts already-marked entries as `gone`, and whether a later Triage tap still finds the bullet. An implementer would guess. Fix: state that the digest of a marked bullet is taken with the marker removed (or with it, but pick one), and add a test that an item marked by B keeps the same `board=` and is still found by a later `backlog` tap.
- Scope `answers.py` digest rule, "An entry whose digest matches no untagged item counts as `gone`... The digest item is then deleted" - `tag_item` returns None both when no item matches and when two untagged bullets share a digest, and when `newticket.replace` fails. The ticket does not say whether the last two count as `gone` (so the digest item is deleted and the owner's answer is silently lost) or leave the digest item on the board for a retry. This is a hotspot under "No owner answer is lost", and no criterion has a test for it. The ticket's own partial-failure sentence says "a re-run after a partial failure finishes the rest", which only works if the digest item survives a failed write. Fix: state that only "no matching item" counts as `gone`. Any other failure (duplicate text, write failure) leaves the digest item in place and the rule returns no detail. Add a criterion with a test that a digest whose entry fails to write is kept and a re-run finishes it, so the test fails if the digest item is deleted early.
- Scope Prose, `pipelines/milestone.md:12` - the discover row says "its items get triage unless `discovery.autoFile` takes them", which is the same sentence the ticket re-reads in `standalone.md` and `docs.md`, but `milestone.md` is not listed. Each reader follows only the file it loads. Fix: add `pipelines/milestone.md` (row 12, and check row 14's "any triage question intake has not filed") to the prose list under the same "edit only where it says a question is always filed" rule. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=1
