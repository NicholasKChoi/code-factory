# ENG-288 spec gate, round 4

Read at `origin/main` after `git fetch`. ENG-287 is not integrated (`needs_spec` in TASK-GRAPH), so its end state is read from its ticket.

## Lint
`ticket-lint.py` printed no errors. Its warnings are `sibling-overlap` (see Notes) and four `path` warnings that are all expected: `run-command.py` and `serve.py` are new files, and `design/M7.md` is in the project dir, not the code repo.

## Checks
1. Grounded scope: `serve.sh`, `test_serve.py`, `test_allow_coverage.py`, `modelcheck.py` (`loop` kind exists), `plugin.script_cmd`, `RENAMES` and the call lines in `agents/review.md:53,64`, `commands/init.md:181`, `commands/manage.md:65` and `references/common.md:128-130` all exist. Respec 1 fixed the two gaps from round 2: `allow.py` has no `serve.sh` text, and `test_python_allow_rules_migration.py:183-184` is left alone.
2. Testable criteria: each has an observable outcome (model test, pipe-capture test, process-group test, quick-exit test). The two search criteria cover prompt and docstring wording only. The tests that depend on the change are `test_serve.py:35` and `test_allow_coverage.py:104,195,214,216`, and Scope names both files. `test_python_allow_rules_migration.py` is named as unchanged. No other test names `serve.sh`; I searched `tests`, `scripts`, `docs`, `templates`, `hooks` and `pipelines`.
3. Open questions: none.
4. Invariants: stated, and no criterion contradicts one.
5. Contracts: `script_cmd("run", ...)` resolves through `RENAMES` to `run-command.py` once ENG-287 lands. `ModelCase`, the `{script}` token and the `loop` kind match `modelcheck.py`.
6. Size: LOC 70 plus the model and tests. Fine.
7. Diagrams: not needed.
8. Decisions: consistent with the M7 port rules, except gap 1.
9. On merge: `none`.
10. Risk: `standard` is right. `serve` is not in `criticalPaths`.
11. Docs: every `serve.sh` mention at the base is in Scope. They are the four prompt files, `test_allow_coverage.py`, `test_serve.py` and the script. Migrations are frozen. `docs/guide.md` and `README.md` hold none.
12. Input validation: not applicable (argv has at most 4 fields).
13. Correct as written: the ticket's description of `serve.sh` matches the code. It kills the group, records the leader pid (`setsid` execs directly from a background job, so `$!` is the leader), checks the port through `/dev/tcp`, and uses the state-dir fallback. After ENG-287 the leader execs the command, so the group leader stays the server.
14. No throwaway work: ENG-287 edits the same call lines in `commands/init.md` and `commands/manage.md`, and it is a stated dependency.
15. Unverified assumptions: `none` is acceptable, since a real `http.server` exercises everything.
16. Not applicable (standard risk).
17. No exception clauses added.

## Notes
- `sibling-overlap` warnings (ENG-270, 271, 272, 273 and others) are shared files only: `commands/manage.md`, `commands/init.md`, `references/common.md`, `test_allow_coverage.py` and `allow.py`. The edited lines differ (each ticket edits its own script's call line), so they can run in parallel, but later merges will need a rebase.
- Today's `serve.sh` treats an empty `CODE_FACTORY_SERVE_DIR` as unset (`:-`). Scope states the empty rule only for `XDG_STATE_HOME`. "Behavior is the `.sh`'s" covers it, but a model row for it would pin it.
- The end state of ENG-287 (`run-command.py`, `script_cmd("run")`) is a precondition. The implementer must wait for its merge or read its tip.

## Spec gaps
- Context versus Out of scope - Context says a bug the model exposes "goes to BACKLOG.md as a `[follow-up ENG-288]` item", and design/M7.md Behavior rules "port" says the same. Out of scope lists "BACKLOG.md edits (a quirk the model exposes is reported, not fixed)". An implementer cannot tell whether to write the item or only report it. Fix: make Out of scope say what the `[follow-up ENG-288]` item rule requires: either the implementer adds the BACKLOG.md item (and BACKLOG.md joins Scope), or the report lists each quirk and the manager files it. Pick the one the design's "port" rule states and use the same wording in Context and Out of scope. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
