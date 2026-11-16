# ENG-046 spec gate, round 2

**Verdict**: READY

Both round-1 gaps are closed. Checked against origin/main.

- The `prev == origin/<branch>` stop now gets a neutral message that names both causes. This is the local rewrite and an earlier stopped call's fetched move. The ticket states that ancestry cannot separate the two.
- The repeat-call test keeps its assertion and has its own criterion (criterion 2).
- Criterion 3 names the squash-merged and empty-`prev` cases, which keep their present message.

## Grounding checked

- `scripts/checkout.sh` has `guard_replay` at line 401 and `decide_reconcile` at line 373, which calls `guard_replay` at line 392.
- The three stops in `guard_replay` match the ticket:
  - empty `prev` gives "(none)";
  - the `merge-base --is-ancestor prev local` check gives "($prev)";
  - the not-above check gives "($prev)".
- With `prev` non-empty and equal to the current `origin/<branch>`, only the ancestor check can fire. `decide_reconcile` returns early when the branch descends from `origin/<branch>`. The ticket's claim holds.
- `tests/acceptance/test_checkout.py` has `assert_guard_stop` at line 852, matching the leading statement "above the origin tip this checkout last fetched". It is used at lines 877, 887 and 897, so the leading statement must stay in every guard stop. The ticket requires exactly that.
- `commands/manage.md` Batch gate has the guard wording at lines 769-771, 780 and 889. No other doc in `agents/` or `pipelines/` describes the guard, so the Scope grep should find only manage.md and the `checkout.sh` header (line 81).
- Risk is standard, size is about 15 LOC, no dependencies, and `On merge` is `none`. The diagram statement is fine.
- The owner open question concerns a separate follow-up (step 4 behaviour). The ticket states that the exit stays 4 for now, so it is non-blocking.

## Notes (non-blocking)

- Criterion 4 and criterion 1 quote the phrase "origin did not move" as the required content. The implementer should treat it as the content (this call's fetch left `origin/<branch>` unchanged) and not as an exact string. The tests should match a stable substring that the ticket's wording supports.
- Criterion 4's case (this call's fetch moved origin and the branch was also rewritten locally) has `prev` different from `origin`. The existing squash-merged test already exercises that path. The new test only needs to assert that the added statement is absent.
