# ENG-014 spec gate 1

Verdict: NEEDS_SPEC

## Gaps

1. Scope, third bullet, and criterion 1 (docs row is backwards, so it can pass vacuously). The ticket says
   the `docs` row "needs the base branch to be unchanged since the record, otherwise it is due for the
   wrong reason". At origin/main, `scripts/discovery.sh` `due` does this for docs: if the early-due
   condition were widened, the interval `continue` is skipped, and then `if scanner == "docs" and
   last.get("sha") == sha: continue` skips docs anyway. With the base unchanged, docs is never due, so
   the row cannot fail whatever the early-due rule is. The row only guards the early-due rule when the
   base has advanced since the record. An implementer following the ticket literally writes a docs
   row that cannot fail, and the mutation check passes only because of the milestone row.
   Fix: for docs, record the run, then advance origin/main (the pusher-clone pattern in
   `test_docs_waits_for_the_base_to_advance`), so the sha check passes and only the interval and
   early-due rule decide. Replace the Scope bullet with: "the docs row advances the base after the
   record, so docs is eligible on its sha check and stays not due only because the early-due rule
   excludes it". Add a criterion that the docs row has an advanced base, and check that the
   mutation makes the docs row fail by itself, not only the milestone row.
2. Criterion 3 (mutation check) quotes the current code (`scanner == "standalone"`) instead of stating
   behavior. Fix: "making a not-due scanner other than standalone due early for a newer issue makes
   the milestone row and the docs row each fail; the implementer runs this per scanner and records it".
   Per-scanner is needed because of gap 1.
3. Criterion 2 / Scope "same setup": `only(...)` leaves a single scanner enabled, so the
   standalone check needs its own recorded run and stub. Say that the standalone check records
   standalone inside its interval, with an `issue` watermark below the stubbed number. It runs in
   the same test via `subTest`, so the stub is the same.

## Checked and fine

- Files and helpers exist: `tests/acceptance/test_discovery.py` has `only`, `record`, `due`; the
  existing tests use `s.stub_gh`. The `due` early-due path is as described (`new_issue` plus the
  watermark).
- Test-impact: nothing is changed besides adding a case, so existing tests are unaffected.
- Risk, Invariants, Unverified assumptions (gh is stubbed, and the real call is already covered by
  existing tests), On merge, Diagrams, Dependencies: OK. No open questions. No docs change: the
  `discovery.sh` header comment already states the rule.
- No TASK-GRAPH overlap with other tickets (ENG-022 touches a common.md doc only).

## Notes

- The new case's name should state behavior ("only standalone is due early for a newer issue").
