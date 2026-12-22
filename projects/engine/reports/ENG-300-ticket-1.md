# ENG-300 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-300-port-simplify-proof.md

## Summary

Port `simplify-proof.sh` to `simplify-proof.py` (Feature, M7, scripts, risk standard, about 100 LOC, Depends on ENG-264, ENG-266, ENG-268). Risk stays standard: the script is not in `criticalPaths`, and no strongModelTriggers item applies. The ticket follows the port recipe: model (`models/simplify-proof.json`, `test_simplify_proof_model.py`) passing on the live `.sh`, then the `.py` (heredoc becomes the module body), then callers, then delete the `.sh` with `origin.commit` set to the PR base.

Sites found by search at origin/main (excluding frozen migrations):
- `agents/simplify.md` (Report: the pointer to the script's header).
- `commands/upgrade.md` (allow-rule check list bullet).
- `scripts/gate.py` (docstring; the call line goes through `script_cmd` after ENG-265).
- `tests/acceptance/test_simplify_proof.py` (`SCRIPT`, `header_exits` which splits at `set -euo`, and the allow test).
- `scripts/allow.sh` table, left to ENG-267.
- No shell caller, no `docs/`, README, `templates/`, or bot mention.

Q1 (owner answer): no parser of a line naming `simplify-proof.sh` exists at the base (`gate.py` only shows the last stderr line in a needs-you text). The ticket has the implementer re-run the search and list any reader found.

Criteria cover: model on both impls with mutation cases, the existing cases against the `.py`, the git ancestor check for `commit` proofs, usage text naming `.py`, the allow test, `gate.py` running the `.py` with no `.sh` present, a docstring-equals-old-header test, py_compile and the full suite.

Diagrams: none required (single-component, no core loop). Open questions: none.

## Lint

`ticket-lint.py --graph --spec` exits 0 with no errors. Warnings left standing:
- `review-only` on the criterion for `agents/simplify.md` and `commands/upgrade.md` wording; it is prompt text no test runs, so the review-checked form is correct.
- `sibling-overlap` against ENG-269..ENG-289 and ENG-307, which name `commands/upgrade.md` (the allow-check list, a hub file), `scripts/allow.sh`/`allow.py` (the `allow` table, a hub file), `gate.py`, and `test_gate.py`. The upgrade.md and allow edits are separate bullets that the rebase agent resolves (plans/M7.md "hub conflicts"). `gate.py` is edited by each port at a different docstring or call line, so those conflicts are mechanical. The one nearby overlap is ENG-299 (batch-risk port, not yet written): its docstring edits (lines 3, 28, 31) sit three lines above this ticket's (line 34). Its hunks may touch the same context lines. No edge is added, per the plan.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-300-port-simplify-proof.md
risk: standard
questions: 0
