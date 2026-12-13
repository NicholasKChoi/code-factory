# ENG-224 spec-gate (round 4)

Read at `origin/main`. ENG-222 and ENG-223 were judged from their tickets. `ticket-lint.py` printed no errors. It printed 10 `sibling-overlap` warnings and 1 `review-only` warning.

## Notes

- Both round-2 gaps are closed.
  - The `state` path form is now stated: absolute, or `$FACTORY_DIR`-relative, never the `PROJECT_DIR`-relative `research=` form. It appears in the Links rule and as a pointer in each filer file. Criteria 2, 4 and 6 cover it.
  - Filing and criterion 4 no longer name the 5-link limit. They point at the Links rule.
- `sibling-overlap` warnings.
  - `commands/manage.md` and `docs/guide.md` are `hubFiles`, so the rebase resolves their overlaps.
  - ENG-227 and `templates/QUESTIONS.md`: ENG-227 does not edit the rule list, per round 2.
  - ENG-231 and `scripts/next.sh`: this ticket leaves `next.sh` unchanged.
  - ENG-228 and the Handoffs paragraph: the ticket keeps one statement and leaves the design-handoff sentence alone.
  - Parallel running is fine.
- The `review-only` warning is on the criteria. Criteria 2 to 10 are on prompt, doc and template text, so reviewer-confirmed is allowed. Criterion 1 is the runnable check (the allow-coverage test).
- Grounding spot-checks at `origin/main`.
  - `agents/research.md` lines 61-72 hold the hand-built permalink recipe, the state-dir exclusion and the "one or two lines" limit, as Scope says.
  - `templates/QUESTIONS.md` "Answerable as is" holds the 1900-character sentence.
  - `templates/RCA.md` `Debug branch` holds `debug/<id>` and its preview URL together.
  - `agents/debugger.md` has an "Owner steps" section.
  - `pipelines/debug.md` has the WAITING step that files `kind=repro`.
- Minor, not blocking. `agents/debugger.md` Owner steps says the item body gives "the URL to open" in each repro step, and the Links rule says the body never repeats a URL. Those are app URLs the owner opens, not board links. The implementer should leave that sentence alone.
- Risk `standard` is right: prose only, no `criticalPaths` symbol.
- Item 17: the ticket adds no rule exception.

## Verdict
verdict: READY
