# ENG-288 spec gate, round 6

Read at `origin/main` after `git fetch`. ENG-287 is `spec_ready` and not integrated, so its end state comes from its ticket.

## Lint
`ticket-lint.py` printed no errors. Warnings are `sibling-overlap` and `path`.
- `sibling-overlap` is shared files only (`commands/manage.md`, `scripts/allow.py`, `test_allow_coverage.py`, `origin/main`, `/dev/null`). Each ticket edits its own script's call line, so they can run in parallel and later merges rebase.
- `path` warnings are for `run-command.py` and `serve.py` (new) and `design/M7.md` (project dir).

## Checks
1. Grounded: `serve.sh`, `test_serve.py:35`, `test_allow_coverage.py:104,195,214,216`, `plugin.script_cmd` and RENAMES, `modelcheck.py` (the `loop` kind, `exits`) exist. The call lines are at `agents/review.md:53,64`, `references/common.md:128,130`, `commands/init.md:181` and `commands/manage.md:65`.
2. Testable: every criterion names an observable outcome (model test, pipe-capture test, process-group test, quick-exit test). The two search criteria cover prompt and docstring wording only. I searched `agents`, `commands`, `pipelines`, `references`, `docs`, `scripts`, `tests` and `templates` for `serve.sh`. The tests that name it are `test_serve.py`, `test_allow_coverage.py` and `test_python_allow_rules_migration.py:183-184`. The first two are in Scope. The third is explicitly left unchanged because it is the frozen migration's rule table.
3. Open questions: none.
4. Invariants: stated, and no criterion contradicts one.
5. Contracts: `script_cmd("run", ...)` returns `[sys.executable, run-command.py, ...]` once ENG-287 lands. `ModelCase`, `{script}`, kind `loop` and exits match `modelcheck.py`.
6. Size: LOC 70 plus the model and tests. Fine.
7. Diagrams: not needed.
8. Decisions: round 4's gap (BACKLOG.md edits versus the `[follow-up ENG-288]` rule) is closed by Scope item 6. Context and Out of scope now say the same thing.
9. On merge: `none`.
10. Risk: `standard` is right. `serve` is not in `criticalPaths`.
11. Docs: every `serve.sh` mention at the base is in Scope. They are the four prompt files, the two tests and the script itself.
12. Input validation: not applicable (argv has at most 4 fields).
13. Correct as written: the description matches `serve.sh`. It uses a state-dir fallback with `:-`, `setsid` with the leader pid in the pid file, group kill on stop, `/dev/tcp` listening check, and exit codes 0, 1 and 2. At the base the script still calls `run.sh`, and the ticket states ENG-287 changes that.
14. Throwaway work: ENG-287 edits the same call lines and is a stated dependency.
15. Unverified assumptions: `none` is acceptable, since a real `http.server` exercises everything.
16. Not applicable (standard risk).
17. No exception clauses added.

## Notes
- Today's `serve.sh` treats an empty `CODE_FACTORY_SERVE_DIR` as unset (`:-`). "Behavior is the `.sh`'s" covers it, but a model row would pin it.
- The implementer must wait for ENG-287's merge or read its tip (the `Depends on` line states it).

## Verdict
verdict: READY
