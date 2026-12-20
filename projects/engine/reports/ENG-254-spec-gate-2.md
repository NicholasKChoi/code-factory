# ENG-254 spec-gate report 2

Read at `origin/main`. The Depends-on ticket ENG-246 (`scripts/state.py`) is not integrated and has no branch. I read its ticket for the `state.graph` contract. Nothing in the ticket conflicts with that contract.

`ticket-lint.py` printed no errors. It printed two kinds of warning.
- **sibling-overlap:** `commands/manage.md`, `scripts/run-pass.py`, `docs/guide.md`, and the allow and load-budget tests are shared with ENG-247 through ENG-257. The ticket says siblings own the other `manage.md` sections, which covers the overlap. See Notes.
- **review-only:** this is criterion 8, the `manage.md` prose. It is text no test can run, so reviewer confirmation is allowed. `test_load_budget.py` and `test_allow_coverage.py` back it.

## Checked and fine
- **Scope and code:** `rework_sections`, `latest_rework`, `criteria_items`, `apply_criteria`, `REWORK_HEAD`, `SOURCE`, and `CRIT_ITEM` exist in `run-pass.py`. `Pass.bounce` matches the described write half. `latest_rework` is also read at lines 970, 1022 and 1468.
- **Heading shapes:** `ticket-lint.py` `REWORK_RE` accepts `(<gate>)` and `(<gate>, text)`. It rejects `(<gate>, rebase)`, as the ticket says.
- **Name search:** no other test or doc references the moved names. The `run-pass.py` header paragraph "Driver-written Rework" exists. The `docs/guide.md` "itself" sentence (line 585) stays true if the writer is named as the driver or script.
- **Risk:** `standard` is right. No `criticalPaths` entry applies. The INVARIANTS entry "Merging stays gated" is named.
- **Other items:** the Rework-format statement in `manage.md` is the only one, so item 17 does not apply. `On merge: none` is correct, and no migration is needed.

## Notes
- ENG-255, ENG-253 and others also edit `run-pass.py` and `manage.md` in separate regions. A Depends-on or a "parallel is fine because regions are disjoint" line in the ticket would quiet the sibling-overlap warnings.
- Criterion 7 asserts "the driver sets the row once per bounce". Make it a test on the run log or the graph. A reviewer cannot confirm it by reading.

## Spec gaps
- Scope CLI / exit table - The script parses `<report>` through `verdict.parse`. The ticket does not say what exit code and stderr a `verdict.Unparsed` report gets, or a report whose verdict word is not a bounce word, such as `APPROVE` or `PASS`. `verdict.py` itself uses exit 3 for unparsed, but this script's exit 3 means "no Required fixes". An implementer would guess, and the manager's exit table cannot be written. Fix: state the exit code for Unparsed (probably 2, reason on stderr, nothing written). State that a non-bounce word with no fixes is exit 3. Add a criterion for the Unparsed case.
- Scope `run-pass.py` integration - "Every observable result stays the same" and "double-setting the row must not occur" cannot both hold unless `append` has a defined seam. Three observable results depend on that seam.
  - The driver logs `set <id> rework reworkCount=<n>` and keeps its in-memory move and `touched` bookkeeping, but `append` calls `graph.sh set` itself.
  - `Pass.lint_ticket` logs lint warnings on success.
  - The handoff reason `ticket-lint after Rework n: <first line>` needs the lint output and N.

  An implementer must invent how the driver gets these. Fix: state in Scope what `append` returns or raises, so the driver can log from it. For example, it returns N, the new `reworkCount`, and the lint warning lines. Its lint error carries the first lint line and N. Also say whether `append` sets the row or takes a flag so the driver sets it. Add a test criterion that a driver bounce leaves a single `set <id> rework` log line and unchanged lint-warning log lines.
- Scope flags - The ticket does not say what `--rebase` means for `<gate>` and the report. It writes the heading `(rebase)`, but `<gate>` still picks the `verdict.parse` agent and the passed-tips drop. It also does not say what `--text` plus `--rebase` together do, or whether `--text` is valid with a gate other than `review`. The ticket's own manager wiring uses only `--text`, and the Rebases and ESCALATE callers stay hand-written. So no caller of `--rebase` is named. An implementer would guess the behavior or leave the flag untested. Fix: name the caller that uses `--rebase`, or drop the flag. State that `--text` and `--rebase` together exit 2. State that `--text` with a gate other than `review` is rejected or what it does, and what the Source line carries under `--rebase`.

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=0
