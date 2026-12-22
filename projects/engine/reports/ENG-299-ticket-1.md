# ENG-299 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-299-port-batch-risk.md

Summary: "Port batch-risk.sh to batch-risk.py", component scripts, Feature, M7, Risk standard (confirmed: not a criticalPaths entry, no strongModelTriggers hit; about 40 lines of logic), LOC about 50. Depends on ENG-264, ENG-266, ENG-268. It follows the port recipe: model and model test on the live `.sh`, the `.py`, callers and mentions, then delete the `.sh`. Criteria cover:
- the model on both impls;
- the rank outputs, the unknown risk word with exactly one warning, and exit 2 with usage;
- a leading-dash branch (`-h`, `--help`) taken as a branch. The `.sh` does this, so the port must hand-parse argv and not use argparse;
- the deleted `.sh`, the `.py` header and shebang, and the gate and fast-path callers working through the `.py`;
- the messages in gate.py and run-pass.py naming the `.py`, with every reader accepting both forms (the grep found none);
- prompt and doc statements, and test renames.

Findings:
- No prompt holds a `bash .../batch-risk.sh` call line. The callers are only gate.py and run-pass.py, both via the resolver after ENG-265. The prompt edits are four mentions: agents/simplify.md, commands/manage.md, references/manage/prs.md, and the commands/upgrade.md allow-check entry.
- Messages naming the script (Q1 applied): two in gate.py, two in run-pass.py, and the matching text in test_run_pass.py `test_batch_risk_fails`. The stub there becomes a `.py`.
- Docstring mentions in gate.py, run-pass.py, and model.py, plus a header comment in `scripts/simplify-proof.sh`.

Diagrams: none (single-component, outside the core loop).
Open questions: none.

Overlap and lint:
- `scripts/simplify-proof.sh` (header comment) will also be replaced whole by the AJ port (ENG-300, not yet written). AJ should depend on ENG-299 or leave that comment alone. I recommend `Depends on` ENG-299 for ENG-300.
- ticket-lint `sibling-overlap` warnings stand. They are hub files (README.md, commands/manage.md, commands/upgrade.md, tests/acceptance/test_allow_coverage.py), where the plan says the rebase agent resolves conflicts. The `scripts/gate.py`, `scripts/run-pass.py`, and `tests/acceptance/test_run_pass.py` overlaps with ENG-270, ENG-289, and ENG-269 touch different lines (message strings), so they can run in parallel and conflicts are mechanical.
- Lint errors fixed: Invariants now names the three entries lint required.
- No scratch checkout made, so nothing to remove.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-299-port-batch-risk.md
risk: standard
questions: 0
