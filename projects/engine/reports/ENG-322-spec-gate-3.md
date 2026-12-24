# ENG-322 spec-gate (round 3)

ticket-lint: exit 0, no errors or warnings. Read at origin/main.

Both round-2 gaps are closed. Scope's docstring item now names the `merge` `forced: no` sentence and the lean pass-for sentence. The existing-tests item names `test_next_chat.py` "answered handoff", the `test_next_property.py` `oracle()` rule, the `test_next.py` rows at lines 338 and 765, and the `drive-loop.json` `idle` state. A property-oracle criterion was added.

Checked and fine:
- `decide`, `notes`, `answered`, `movers`, and the `RULES` row names exist as described.
- The `then:` pick of a `merge` comes from a recursive `decide(...).pick`, so adding notes to `why:` leaves it unchanged.
- The two unreadable-file rows raise `Failure` before notes run, so they still exit 1.
- `references/manage/merge.md:45` says `merge` with `then:` `wait` or `drained` is `forced: no`. That case cannot hold with an answered item, because `movers` then keeps the pick off `wait`/`drained`. The sentence stays true.
- Risk `standard` matches: no criticalPaths or strong-model trigger.
- Open questions: none.
- Overlap with ENG-309 on the drive-loop comment is sequenced by Depends on.
- The lean `why:` duplication is covered by the no-duplicate-ids rule in Scope.

## Notes

- The `commands/manage.md` Mode `next` text near line 566 ("a pass that drains past a `forced: yes` pick has skipped work") needs no edit. Scope's step 2 addition covers it.

## Verdict

verdict: READY
