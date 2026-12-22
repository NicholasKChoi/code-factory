# ENG-283 spec-gate report 2

Read at `origin/main` after `git fetch`. I made no scratch checkout. The dependencies ENG-269 and ENG-273 are not integrated and have no branch tip, so I judged the callee end state from the ticket text only.

## Notes

- `ticket-lint.py` reported one error (`scripts/allow.sh` does not exist, gap 1), the LOC warning, a review-only warning and a code-search warning. The code-search warning on the last-but-one criterion is a false positive: tests prove it. The remaining output is `sibling-overlap` warnings for ENG-270, ENG-271 and ENG-272 on the hub files `commands/manage.md`, `references/common.md`, `README.md`, `gate.py`, `run-pass.py`, `test_run_pass.py` and `test_load_budget.py`. Those are rebase-level text conflicts, not a design conflict. They can run in parallel if the implementer rebases onto whichever lands first.
- Item 1 (grounded scope): the files and functions named exist at base (`scripts/checkout.sh`, `scripts/plugin.py` with `script_cmd`, `tests/acceptance/models/checkout.json`, `test_checkout_model.py`, the callers). `scripts/pull-main.sh` and `scripts/push.sh` do not name `checkout.sh` at base, and the ticket only says "for example", so that is harmless.
- Item 13 (correct as written): the quoted `.sh` messages exist (`lost a race`, `could not remove`, `kept ... (remove failed)`, `absent`, the `normal-shell:` line, the reasons `live row`, `no graph row`, `debug branch`, `legacy worktree` and `no checkout tag`, the exit-5 rerun text, and the `CODE_FACTORY_FETCH_TIMEOUT` check before any fetch). The `.sh` rerun text is `bash '$self' convert '$factory'`, so the ticket's `.py` form matches.
- Item 11 (docs) and the search for the names the ticket changes: `checkout.sh` appears at base in these files, and the ticket's caller list covers each of them.
  - Prompts: `agents/*.md` (acceptance-test, babysitter, debugger, designer, discovery, docs, implementer, planner, rebase, research, review, simplify, spec-gate, suite, tech-lead, ticket), `commands/manage.md` (including the sample issue line at line 310), `pipelines/debug.md`, `references/common.md` and `references/manage/merge.md`.
  - Scripts: `scripts/batch.py`, `scripts/gate.py`, `scripts/rebases.py`, `scripts/run-pass.py`, `scripts/rebase.sh` and the `scripts/code-repo.sh` header.
  - Tests: `test_checkout.py`, `test_checkout_model.py`, `test_task_clones_migration.py`, `test_allow.py` (line 116, the name list), `test_run_pass.py`, `test_gate.py` and `test_fetch_wording.py`. The last is prose-only, and the ticket keeps it.
  - `docs/`, `README.md` and `templates/` name no `checkout.sh`.
  - `test_plugin_callers.py` stubs `checkout` through `script_cmd`, so it is unaffected.
- Item 14: the `rebase.sh` call-line edits are forced by deleting `checkout.sh`, and ENG-284 depends on this ticket, so there is no throwaway work.
- Item 15: the Unverified assumptions field covers the platform and `PATH` behavior the port relies on.
- Item 17: the ticket adds no rule exceptions.
- Item 9 (`On merge: none`) and item 10 (Risk `high`) are correct. Item 12 does not apply, since the ticket changes no input schema.
- Size: the LOC estimate sits at the ~800 ceiling and states why it is one unit. Any growth in the `.py` pushes it over. The implementer should report it if it does.

## Spec gaps

- Scope item 3 (Callers, comments bullet) - names `scripts/allow.sh`, which does not exist at `origin/main` (the allow port, ENG-267, is integrated and the file is `scripts/allow.py`; `ticket-lint` errors on the path), so an implementer would look for a file that is not there - fix: change "any comment in `scripts/allow.sh` or its ported file" to name `scripts/allow.py` [mechanical]
- Acceptance criterion 1 (`origin.commit` is the PR's base tip, "review checks it") - this is a reviewer-only criterion on runnable data, which is a gap at every risk (`ticket-lint` review-only warning). A stale or wrong `origin.commit` runs the wrong archived copy in the `sh` impl, so it can silently weaken the whole equivalence proof. Proposed fix: add a test criterion on the property. `origin.commit` resolves in the repo and is an ancestor of `HEAD`. The `scripts/checkout.sh` blob at that commit is the last version of the file before the PR deleted it (the test finds that last version with `git log --format=%H -- scripts/checkout.sh`). Drop "review checks it".
- Scope item 2 (Temp dirs) and criterion 78 - Scope requires the temp dir to be removed "on every exit, including an exit through an error and a signal that Python can handle", but no criterion has a test for the signal or error exit. The "no `.tmp-*` dir behind" wording covers only the normal exit paths. The base's `on_exit` EXIT trap also does `cleanup_parents` after `rm -rf`, which is a destructive step on the `criticalPaths` area with nothing pinning it. An implementer could skip the signal handler and pass every listed test. Proposed fix: add a criterion that a create killed by SIGTERM or SIGINT mid-fetch or mid-clone leaves no `.tmp-*` dir under `<root>` and no new empty parent dir, and that an error exit does the same. Name the test (`test_checkout.py`).
- Acceptance criteria 2-4 (`read_rows`, `judge_checkout`, `clear_scratch_path` as criterion subjects) - each criterion names a function of the current `.sh` as its subject instead of stating the behavior, so a `.py` that names things differently could not be checked against it - fix: reword the three leading clauses to the observable behavior (`clean` reads every project's graph and archive before any removal; `clean` judges each checkout by kind then by row; `scratch` refuses before it changes anything) and keep the function names in Scope only, where `criticalPaths` uses them [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 4 owner=0 mechanical=2
