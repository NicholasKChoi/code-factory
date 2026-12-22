# ENG-275 ticket report (3)

Re-spec 1 of `tickets/ENG-275-port-ci-wait.md`, folding in the two mechanical gaps from spec-gate report 2.

- Scope 3's tests bullet is now a rule. Any test assertion, fixture string, or fake that expects text printed by a changed script, or the old name `ci-wait.sh`, takes the new `ci-wait.py` name.
- Examples named: `test_plugin_callers.py` (the `run-pass.py` ci-wait handoff row), and `test_required_checks_end_to_end.py` (docstring and the line-17 expectation).
- `test_plugin_callers.py`'s `babysit.py` ci-wait row is named as needing no change.
- I searched the tests for `ci-wait` (git grep at `origin/main`). The only other hits are `modelcheck.py`'s script-name list, `test_run_pass.py`'s `.sh` stub (kept via the resolver's `.sh` fallback), `test_automerge.py`, and `test_babysit.py`. All were already covered.
- I added the `## Re-spec 1` section. No criterion changed.
- Lint: no errors. It prints sibling-overlap warnings (ENG-269/270/273/277/278/280/281/283/289/299 on `run-pass.py`, `merge.sh`, `test_run_pass.py`, `test_automerge.py`, and `babysit.py`), which stand. The ticket makes only name and wording edits in those files, so they can run in parallel and conflicts are mechanical. It also prints one review-only warning, on the docstring criterion, which is text no test can run.
- No diagrams changed. No open questions.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-275-port-ci-wait.md
risk: standard
questions: 0
