# ENG-240 spec-gate 6

Base `origin/main`. `code-repo.sh` printed `/home/choin/git/code-factory`. `ticket-lint.py` exited 0 with no errors or warnings. All Depends-on tickets are integrated, so I read code at `origin/main`.

The gap from spec-gate 4 is closed. Re-spec 2 adds a repeatable `--skip-item <file:line>` with exact matching to `check`, a criterion covering a skipped item, an unskipped item, and line 1 against line 12, and the review.md edit that drops the delta-range instruction.

Checks that pass:
- `scripts/mutation-items.sh` takes exactly `<checkout> <base>` and exits 2 otherwise. `tests/acceptance/test_mutation_items.py` `test_usage_errors` pins exit 2 for `(code, "HEAD", "x")`, which does not start with `check`, so the new dispatch leaves it passing. `test_mutation_items_stamp.py` does not touch usage.
- The prose sites exist: `agents/implementer.md` lines 74-83 and 159-164, `agents/review.md` lines 96-110, the `docs/guide.md` GATES row. `commands/manage.md` is 176502 bytes against `MANAGE_LIMIT` 180000. A grep of `commands`, `pipelines`, `references`, `templates`, `docs` and `README.md` finds `mutation-items` only in the guide row and in the sites above.
- `verdict.py` applies the empty/`none`/`gap` last-cell rule to table rows, as the ticket quotes, and stays unchanged.
- Criteria are testable through a script test and the existing load-budget test. The prose criterion is reviewer-confirmed text, which is allowed. No criterion quotes a stale count or list.
- Type, risk (standard; no `criticalPaths` symbol), size (about 140 LOC), Depends-on, `On merge: none`, Open questions (none), and Unverified assumptions (none; local script only) are consistent. The ticket adds no rule exception.

## Notes
- `verdict.py` also blocks an empty, `none` or `gap` last cell on a claim row, while `check` skips claim rows. Harmless, since verdict.py still catches it.
- New tests go in a new file, per Scope. Follow `tests/acceptance/test_mutation_items.py` for the scratch-repo fixture.

## Verdict
verdict: READY
