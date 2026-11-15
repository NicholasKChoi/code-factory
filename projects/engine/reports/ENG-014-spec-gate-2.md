# ENG-014 spec gate 2

Verdict: READY

All three gaps from spec gate 1 are closed.

- Docs row: the ticket now records docs, then advances origin/main with the pusher-clone pattern. `due` runs `git fetch origin` at line 18, so the advanced sha is seen. The sha check then passes, and only the early-due rule keeps docs not due. Widening the rule would make this row fail by itself.
- Mutation criterion: it is stated as behavior and run per scanner. It no longer quotes code.
- Standalone control: it has its own record and watermark, and `only` is called per row.

Other checks, read at origin/main:
- `scripts/discovery.sh` `due` matches the Context text. The header comment already states the rule, so no doc change is needed.
- `tests/acceptance/test_discovery.py` has `only`, `record`, `due`, `s.stub_gh`, and the pusher-clone pattern in `test_docs_waits_for_the_base_to_advance`.
- Nothing existing changes, so existing tests are unaffected. Risk, Invariants, Unverified assumptions (gh is stubbed and existing tests cover the real call), On merge, Diagrams, Dependencies, and Open questions are fine.
- No overlap with other tickets.

## Notes

- Non-blocking: the `milestone` row needs its own `only("milestone")` and `record` inside the subTest. The ticket already says each row sets up its own.
