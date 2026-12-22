# ENG-313 implementer report 3

- Ticket ENG-313, branch eng-313-merge-trailer-cr, tip cc924c4343a8f601aac890c49c7d2aa41dbaf395
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-313-merge-trailer-cr

## Files touched

- scripts/merge.py: `check_run` and `check_decline` also reject `\r` (same `holds a line break` message, exit 2). No other `"\n" not in` site for these two values.
- tests/acceptance/models/merge.json: inputs and transitions `usage-trailer-cr` and `usage-detail-cr`, same state, exit, and stderr as the `\n` rows.
- tests/acceptance/test_merge_model.py: `input_usage_trailer_cr`, `input_usage_detail_cr`; deletes the two generated `test_sh_*_cr` tests, because the sh impl runs the historical merge.sh (model origin commit), which has the same defect and cannot pass them. The py impl holds both rows.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_merge_model.py`: 101 pass (the two `_cr` py rows included).
- `-p test_merge.py`: 35 pass. `commands.unit` (bot/tests): OK, 66 skipped (no discord.py). Lint: `py_compile` of the changed files passed. I did not run the full `commands.lint` string.
- Codegen and build: not set. No pre-existing test edited; the `\n` rows are unchanged.
- No acceptance spec file added or edited; the model module runs in the single-file command above.

## Doc claims

No doc or comment text changed except the test-file comment: "The sh impl runs the historical merge.sh, which accepts a carriage return in the trailer and the detail; only the py impl holds these rows." Evidence: the sh `_cr` tests failed with exit 3 (trailer) and exit 0 (detail) before I deleted them.

## Bug regression at base

Regression: `test_py_usage_trailer_cr` and `test_py_usage_detail_cr` in `tests/acceptance/test_merge_model.py`. At the base the line is the pre-change check, which the mutation breaks below restore (the base's `check_run` and `check_decline` are exactly those one-sided tests). No separate scratch at the base. The failing assertions are the exit code at tests/acceptance/modelcheck.py:371: `3 != 2` for the trailer and `0 != 2` for the detail.

## Mutation checks

`mutation-items.sh` printed `at cc924c4343a8f601aac890c49c7d2aa41dbaf395 7bcfbec8fb40f56f` and listed no items: it skipped `tests/acceptance/models/merge.json` as an unrecognized test file kind, and the Python test file additions are helper methods it does not list. I checked the two new rows by hand.

| Item | Break | Failing line |
|------|-------|--------------|
| tests/acceptance/models/merge.json:107 `usage-trailer-cr` (claims: exit 2 not 3, no declined line on stdout, trailer usage error on stderr) | scripts/merge.py `check_run`: drop `and "\r" not in trailer` (the base behavior) | tests/acceptance/modelcheck.py:371, `3 != 2` |
| tests/acceptance/models/merge.json:111 `usage-detail-cr` (claims: exit 2, detail usage error, no file written) | scripts/merge.py `check_decline`: drop `and "\r" not in detail` (the base behavior) | tests/acceptance/modelcheck.py:371, `0 != 2` |

The checks ran in the `mutate-ENG-313` scratch (`checkout.sh scratch`), which needed no dependency install (stdlib only). Each break was reset with `git checkout -- scripts/merge.py` and `git diff --exit-code`. `tree-record.py` of the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, no status listing, identical.

I ran `mutation-items.sh check` after writing this report. The script printed no item list for this tip, so the table above is hand-built.

## Invariant check

- Merging stays gated: the change only tightens usage validation and runs before any gh call.
- Rules agree across agents: no doc says a trailer or detail may hold `\r`.
- Plugin paths stay portable: unaffected.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: cc924c4343a8f601aac890c49c7d2aa41dbaf395
