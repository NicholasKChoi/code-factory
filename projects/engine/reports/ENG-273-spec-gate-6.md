# ENG-273 spec-gate 6

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-273-port-graph.md` (re-spec 1). Base `origin/main` at `c4a1099`.

## Checks

- ticket-lint (`--graph ... --spec ... origin/main`): 0 errors. Only `sibling-overlap` warnings, which ticket-5's report already explains (each port edits only the lines naming its own script).
- The review-4 gap is closed. At base, `scripts/run-pass.py` `Driver.script` builds `what=f"{name}.sh"` (line 249) and the `FileNotFoundError` text `{name}.sh exit 127` (line 247). The design's "Script names in other scripts' output" decision puts the change in the callee's port PR. The re-spec says how: explicit per-callee text, graph added, others keep `.sh`.
- The test rule matches the base test. `test_run_pass.py` `test_a_failed_py_callee_is_named_by_its_sh_name` has rows `graph` (3) and `code-repo` (4). Only the `graph` row flips to `graph.py exit 3`, and `code-repo` keeps `.sh`.
- The `code-repo` row catches an implementation that derives the text from the resolved file. The `graph` row alone could not, since the stub `.py` is also the resolved file.
- Search at base for `graph.sh exit|list|set` over `scripts bot hooks tests`: only the caller messages and docstrings Scope item 3 lists, plus `test_reconcile.py:218`, which Scope names. There is no parser and no other test that reads `graph.sh exit`.
- Hotspots (item 16): the rework guard (last `status=`, fences), the last-duplicate-wins rule, symlink write-through, bytes kept, and the `-v` escape quirk each have a model-test criterion that fails when the logic breaks. The run-pass text has its own criterion.
- Item 17: the ticket adds no exception clause against a rule stated elsewhere.
- Items 1, 3 to 15: no gap found. Open questions are `none`. Risk `high` fits the `checkout.sh` `read_rows` critical path. The LOC estimate is 175.

## Notes

- The ticket-5 overlap note stands for the manager. ENG-269, ENG-270, ENG-274, ENG-275 and later ports append names to the run-pass set. They should take `Depends on: ENG-273` at their next spec.
- The `graph_sh` helper name in `scripts/reconcile.py:341` is a cleanup for later (review-4 note), not a gap.

## Verdict
verdict: READY
