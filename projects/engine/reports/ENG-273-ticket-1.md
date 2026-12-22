# ENG-273 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-273-port-graph.md

## Summary

"Port graph.sh to graph.py with a state machine model". Type Feature, Milestone M7, component scripts, Risk standard, about 170 LOC.

Depends on ENG-264, ENG-266, ENG-268. It covers the port recipe for `graph`:
- a total model, `models/graph.json` plus `test_graph_model.py`, passing on the live `.sh` first;
- `scripts/graph.py` with the old header, `.sh` changed to `.py`;
- the shell callers' call lines: `babysit-start.sh`, `checkout.sh` (inside `read_rows`), `rebase.sh`;
- message and comment renames in the Python callers (Q1), with both forms parsed. The base search found no parser of such a line, and the implementer repeats it;
- prompt call lines in manage.md, tech-lead, debug and rework.md; the `templates/TASK-GRAPH.md` comment; test path switches; stubs and shims that no longer reach the `.py` (test_run_pass `fake_plugin("graph.sh")`, test_reconcile's `bash` shim); test_task_clones_migration's live-allow assertion;
- deleting the `.sh`.

The criteria name the quirk-prone cases the model must hold:
- awk `-v` escape processing of `\t` and `\\`, which I verified on gawk 5.2.1. It is kept and reported as a follow-up candidate;
- duplicate ids (last row wins);
- the rework guard with fences and the last `status=`;
- non-UTF-8 bytes, a missing trailing newline, and a symlinked graph file;
- the unbound-variable exit with fewer than two arguments, which pins only exit 1 and a non-empty stderr.

No upgrade.md check-list line exists for graph, so nothing changes there. The `templates/TASK-GRAPH.md` edit is comment text, so there is no migration.

Diagram: none (single-component line).
Open questions: none.
On merge: the CONTEXT.md Key surfaces line `scripts/graph.sh` becomes `scripts/graph.py`.

## Lint

`ticket-lint.py --graph --spec` has no errors. Warnings left:
- "path does not exist at origin/main" for the new files (graph.py, the model and its test, ARCHIVE.md). They are new, by design.
- `critical-path` on `scripts/checkout.sh`. Risk stays standard because the edit is one call line inside `read_rows` (interpreter and file name only). It does not change what `read_rows`, `judge_checkout` or `clear_scratch_path` decide, and the `|| die 1` fail-closed branch stays. A criterion pins that `checkout clean` with an unreadable graph exits 1 and removes nothing. Raise to high if you read a call-line edit in `read_rows` as altering it.
- `sibling-overlap` with ENG-282 (checkout model), on `checkout.sh` and `test_checkout.py`. ENG-282 leaves both files untouched and only reads them. I added no dependency, since ENG-283 depends on both. A rule covers the one real interaction: if ENG-282's model test builds graph rows through `scripts/graph.sh` and lands before this ticket, this ticket switches it to `.py`.

## Overlaps

None that need merging. ENG-267 allow-table work and the callers' messages in B's tickets are left to their own tickets.

## Verification note

I ran the base `graph.sh` in the scratchpad to confirm the awk escape quirk. No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-273-port-graph.md
risk: standard
questions: 0
