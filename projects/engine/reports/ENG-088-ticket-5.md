# ENG-088 ticket re-spec (report 5)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-088-simplify-must-run-skill.md (Re-spec 2). ticket-lint.py: clean.

## Summary

"Batch gate simplify agent must run /simplify and prove it", component commands, Chore, Risk now `high` (owner answer Q107, option A), about 110 LOC (new proof-check script about 80, manage.md Batch gate step 2 prose about 30, one allow.sh rule), Depends on none, On merge none. The missing-proof, relaunch-range, and relaunch-once decisions move from prose into a new `scripts/` script: inputs are the report, the run (first or relaunch), and the members bottom-up with branch, checkout, and trimmed flag; it prints members lacking a verified proof line, the relaunch range (each member marked rerun or rebase-only), and a pass/relaunch/stop verdict, with four distinct exit codes (values left to the implementer, stated in the usage header). SHA proofs verify with `git merge-base --is-ancestor <sha> <branch>` (gate Note: not `cat-file -e`). New `tests/acceptance/test_simplify_proof.py` cases: range start at lowest missing trimmed member, SHA on another branch counts as missing, malformed SHA, relaunch run gives stop never relaunch, no trimmed member gives pass, each proof kind, distinct exit codes. Also: allow.sh rule (test_allow_coverage), a `test_manage_next_calls.py`-style row guarding the Batch gate call, `bash -n`/`shellcheck -S warning` via commands.lint, CHANGELOG Unreleased. The parsing-script Out of scope entry is dropped. Invariants add "Merging stays gated" (scripts/** match). Accepted limits recorded in Context: quoted-output and no-change proofs are presence-only; a pre-simplify ancestor SHA passes the ancestry check.

## Diagrams

A Mermaid flowchart of the step 2 control path (first run, script, relaunch, script, pass/stop), since the change now alters a core control loop.

## Open questions

None.

## Overlap

None found (spec gate 4 checked TASK-GRAPH).
