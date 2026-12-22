# ENG-285 spec-gate report

Read at `origin/main` after `git fetch`. ENG-273 (`graph.py`) is not integrated. I read its ticket for the
contract: it edits `babysit-start.sh`'s `graph` call and failure text to `graph.py`, and ENG-285 depends on it.
`ticket-lint` printed three `path:` errors, all for files the ticket says it adds (`graph.py` by ENG-273,
`babysit-start.py` here). The rest of its output was `sibling-overlap` warnings.

## Checks

1. Grounded scope: pass. `scripts/babysit-start.sh`, `scripts/rebases.py` (lines 5, 64, 623, 631, 633), `commands/upgrade.md:74`, and `tests/acceptance/test_babysit_start.py:54` exist as described. A search for `babysit-start.sh` found no other reader or doc outside migrations. The `.py`, the model JSON, and the model test are new.
2. Testable criteria: pass. Every criterion is a test, or a search over docs only. No criterion pins a count or quotes a function name. Tests that depend on the changed text are covered by the Scope rule. I found none that asserts the `babysit-start.sh exit` text: `test_plugin_callers.py` stubs `babysit-start` and `test_rebases.py` only sees the action word.
3. Open questions: none.
4. Invariants: pass. The field lists the relevant ones.
5. Contracts: pass. The graph call and its `graph.py` failure text match ENG-273's scope.
6. Dependencies and size: pass. About 150 LOC, and ENG-264, 266, 268, and 273 are listed. ENG-265 and ENG-267 are integrated.
7. Diagrams: none required.
8. Decisions: pass. The Q1 owner answer is applied.
9. On merge: `none`, valid.
10. Risk: `standard` is right. The script is not a `criticalPaths` entry and none of its logic is a strong-model trigger.
11. Docs: pass. The `upgrade.md` line and the `rebases.py` docstring are in Scope, and my search found no other stale mention.
12. Input validation: pass. The input is CLI arguments, a flat structure, so a hand check is allowed.
13. Correct as written: pass. Type Feature is right. The `.sh` header, exit codes, and checks match the ticket's description.
14. No throwaway work: pass. ENG-273 edits the `.sh`'s graph call, and this ticket depends on it and then deletes the file.
15. Unverified assumptions: `none` is fine. The tests use real `git check-ref-format` and the real `graph.py`, with no fakes.
16. Untested hotspots: not applicable (`standard`).
17. Rule exceptions: none added.

## Notes

- Scope item 3 says that if `rebases.py` "still passes a `.sh` file name", it changes to the base name. At base, line 623 already calls `run_script("babysit-start", ...)`, so only the docstring and the two message lines change. The conditional can be dropped.
- `sibling-overlap` warnings (ENG-269, 270, 271 and others) are on `commands/upgrade.md`, `commands/manage.md`, `README.md`, and `test_allow_coverage.py`. Each ticket edits a different line, such as its own script's denied-call entry. The ticket already says the rebase agent resolves these mechanical conflicts, so parallel runs are acceptable.
- The `babysit` read in the `.sh` is a `sed` that accepts a quoted value and a trailing `# comment`. Those forms are not listed among the model branches, but "quirks kept" and the `.sh` source define them. The implementer may want model rows for them.

## Verdict
verdict: READY
