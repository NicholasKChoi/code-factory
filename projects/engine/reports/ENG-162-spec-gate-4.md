# ENG-162 spec-gate report 4

Verdict: READY

ticket-lint: no errors or warnings (run at origin/main).

Re-check of gap 1 from spec-gate-2 (allow.sh missing from Scope):
- Scope now edits `scripts/allow.sh` (rule plus header list), with a criterion naming it, and the CHANGELOG bullet carries the re-run wording.
- `scripts/allow.sh:67` holds the `tree-record.sh` rule, so the new rule has a sibling to follow. `tests/acceptance/test_allow.py` pins no rule list, only per-flag scripts, so the Existing tests line is correct.
- Untracked-file reading and one-to-one move pairing (spec-gate-2 notes) are now in Scope and criteria, and the spec must cover every recognition pattern.
- Rule sites: "one entry per break" appears only at `agents/implementer.md:145` and `agents/acceptance-test.md:91`. Review's unit paragraph is at `agents/review.md:92`. All are accounted for. Acceptance-test is deliberately unchanged and `common.md` is a sibling ticket's.
- The `docs/guide.md` GATES row (line 148) exists and names `tree-record.sh`.
- Risk standard, size about 150 LOC, no diagrams needed, On merge none, no open questions, no exception clauses, no unverified assumptions.

Notes (non-blocking):
- Criteria for the exit codes and the stderr skip message depend on implementer-chosen wording. Tests should check the stream and exit code, not the message text.
