# ENG-288 spec gate (report 2)

Read at `origin/main`. ENG-287 is a draft and not integrated. I judged its effect from the ticket text and `design/M7.md`. I made no scratch checkout.

Lint: no errors. Warnings:
- `path ... does not exist` is for new or dependency files (`serve.py`, `run-command.py`, `design/M7.md`). That is fine.
- `sibling-overlap` is only on hub files (`commands/manage.md`, `commands/init.md`, `references/common.md`, `scripts/allow.py`, `test_allow_coverage.py`). `REPO.md` `hubFiles` lists `commands/manage.md`, and the M7 design says these conflicts are mechanical and resolved by rebase. Not a gap.

## Checks
1. Grounded scope: `serve.sh`, `test_serve.py`, `test_allow_coverage.py`, `modelcheck.py`, `models/`, and `plugin.script_cmd` exist. Two statements about the base are wrong. See gaps 1 and 2.
2. Testable criteria: fine. The two search criteria cover doc and prompt wording only. The `serve.sh` call lines, the `allow.py` docstring, and `test_allow_coverage.py` are edited in Scope. One test file is missing from the list (gap 2).
3. Open questions: none.
4. Invariants: stated, and no criterion contradicts one.
5. Contracts: `script_cmd`, the `{script}` token, and `ModelCase` match the M7 design and the existing `test_checkout_model.py`.
6. Size: LOC 70, plus the model and tests.
7. Diagrams: not needed.
8. Decisions: consistent with the M7 "port of" rules (ordering, behavior kept, quirks go to BACKLOG).
9. On merge: `none`.
10. Risk: `standard` is right. `serve` is not in `criticalPaths`.
11. Docs: the search at the base finds `serve.sh` in `agents/review.md` (lines 53 and 64), `commands/init.md:181`, `commands/manage.md:65`, `references/common.md:128-130`, and the script and tests. `docs/`, `README.md` and `templates/` hold none. All are in Scope.
12. Input validation: not applicable (argv has at most 4 fields).
13. Correct as written: see gap 1.
14. No throwaway work: none.
15. Unverified assumptions: `none` is acceptable. A real `http.server` exercises everything.
16. Not applicable (standard risk).
17. No exception clauses against a rule stated elsewhere.

## Notes
- The ticket says `serve.sh` already launches through `run-command.py` at its base. At today's `origin/main` it launches through `run.sh`. That holds only after ENG-287 integrates, which is a stated dependency. The implementer must read ENG-287's tip, or wait for its merge, before copying the header and the call line.

## Spec gaps
- Scope 4, `scripts/allow.py` bullet - the ticket says the `allow.py` docstring "names `serve.sh start`". At the base, line 12 reads "--with-run also allows run and serve start" and `allow.py` has no `serve.sh` text. The `("serve", " start *")` rows are keyed by name, not by `.sh`. An implementer would hunt for text to change or invent an edit. Fix: drop the bullet, or say "edit `scripts/allow.py` only if a `serve.sh` mention exists at the base after ENG-287 and ENG-267, none being found at the time of the gate". [mechanical]
- Scope "Tests that depend on the change" - the rule "any other test that names `serve.sh` gets the same rule" would sweep in `tests/acceptance/test_python_allow_rules_migration.py:183-184`. It builds the old and new rule rows for migration 020 as `("bash", "serve.sh", ...)` and `("python3", "serve.py", ...)`. Those rows describe the frozen migration's input and output. Changing them to `serve.py` breaks the test or hides the old rule. Fix: add that file to Scope as left unchanged, since it is the frozen migration's rule table, and keep the "same rule" sentence for tests that call or name the script as a target. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
