# ENG-201 spec gate 4

Checked against origin/main plus the ENG-194 branch tip (not yet integrated).

- ticket-lint with `--graph --spec`: clean, no errors or warnings.
- Scope grounding: `on_ticket` and the Rework step in `scripts/run-pass.py` both call `ticket-lint.py` without `--graph`. The spec-check call already passes it. `self.log` and `self.graph_path` exist. The ENG-194 tip has `sibling-overlap` and a `--graph` call in `commands/manage.md` at both matching steps.
- Existing tests: I added `--graph self.graph_path` to both calls in a scratch checkout and ran `tests/acceptance/test_run_pass.py`. All 99 tests passed, so the real-lint tests do not depend on the missing flag. The scratch is removed.
- The lint prints warnings as `file:line: warning: rule: message`. The `: warning: ` filter matches that form.
- Risk `standard` is right: no `criticalPaths` entry covers `run-pass.py`.
- Unverified assumptions `none` is right: no external service is involved.
- No exception clause is added, so item 17 does not apply.
- Docs: `docs/guide.md` and `commands/manage.md` do not state the order of the risk check and the lint, so no doc goes stale.

Notes: ENG-194 is `tested` and not yet on main. The dependency is stated, and the ticket's wording ("end state after ENG-194") is accurate.

## Verdict
verdict: READY
