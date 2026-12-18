# ENG-240 spec-gate 4

Base `origin/main`. `code-repo.sh` printed `/home/choin/git/code-factory`. `ticket-lint.py` exited 0 with no errors or warnings. All Depends-on tickets are integrated, so I read code at `origin/main`.

Checks that pass:
- The scoped files and the cited test exist. `scripts/mutation-items.sh` takes `<checkout> <base>` and exits 2 on usage errors. `tests/acceptance/test_mutation_items.py` `test_usage_errors` pins exit 2 for a three-argument call whose first argument is not `check`.
- `scripts/verdict.py` `rule_implementer` applies the `""`/`none`/`gap` last-cell rule with the trailing-period and case handling the ticket quotes.
- `commands/manage.md` is 176502 bytes against `MANAGE_LIMIT` 180000, so the ticket's headroom claim holds.
- The prose sites match: `agents/implementer.md` lines 76 and 160-165, `agents/review.md` lines 96-110, `docs/guide.md` GATES row, and the manage.md Gate order row for `needs_review`. A grep of `agents/`, `commands/`, `docs/` found no other site naming `mutation-items.sh` or claim rows.
- Invariants, Type, risk, Depends-on, size, `On merge: none` and Unverified assumptions are consistent. No `criticalPaths` symbol is touched. No open ticket overlaps. The ticket adds no rule exception.

## Notes
- `verdict.py` already blocks an implementer `needs_review` report with an empty, `none`, or `gap` last cell on any table row, claim rows included. `check` skips claim rows for this, so the two disagree on claim rows. This is harmless because verdict.py still catches them. The Scope line "keeps its own last-cell rule unchanged" is correct.
- `agents/review.md` line 105 currently treats the delta range as the place to look for rows. The rewrite moves to the full range always. Say so in the prose edit.

## Spec gaps
- Scope `agents/review.md` / `check` semantics - `check` runs on the full ticket range and requires an item row for every listed item. On a later review, `review.md` excludes the tests an earlier acceptance-test report names as its own, because acceptance-test keeps its own record (`agents/acceptance-test.md`, out of scope). `mutation-items.sh` lists those items too, since they sit in the range. No implementer report has rows for them, so every later review would print a "missing row" line for each acceptance-test test, and review treats each line as a blocking `test` finding. The ticket says `--skip-hash` handles the hash but gives no rule for these items. An implementer would guess: exclude them in review's prose, which is the by-reading comparison the ticket removes, or leave review blocked on false findings. Proposed fix: add to `check` an input that removes items from the required set, for example repeatable `--skip-item <file:line>`, or `--skip-file <path>`. Review passes the items from the earlier acceptance-test report's own tests, and Scope states the rule. Add a criterion: with the option, an item named by it and with no row is not reported, and an unnamed item with no row still is. Alternatively state that `check` is run only before the first acceptance-test report and that review's later passes check the hash-free rows by another stated rule.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
