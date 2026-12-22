# ENG-303 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-303-port-mutation-items.md

Summary: "Port mutation-items to Python" (Feature, M7, component scripts, standard risk, LOC 390). It follows the port recipe: model and model test on the live `.sh`, then `scripts/mutation-items.py` (two heredocs become the module body, about 80 new lines of wrapper), then callers, then deletion of the `.sh`. `check` mode calls the listing in-process instead of re-running itself. Callers switched: agents/implementer.md, agents/review.md, commands/manage.md, the three test_mutation_items*.py files. No shell or Python callers exist. Q1: the script's own messages move to `.py`, and no other script names it or parses its lines, so no dual-form parser is needed. The criteria cover model equivalence, `check` equivalence (including numeric newest-report order), fail-closed git failures, and the loss of `-I` isolation.

Depends on: ENG-264, ENG-266, ENG-268 (plan), plus ENG-271 and ENG-288. Those two edit agents/implementer.md and agents/review.md, which this ticket also edits, so lint's overlap rule required the edge. ENG-288 is later in the chain (ENG-287, ENG-286, ENG-269), so this ticket waits for it. If that wait is unwanted, drop the two edges and let rebase resolve the prompt-file conflicts.

Risk: standard, as the planner set it. About 310 of the 390 lines move unchanged and about 80 are new logic, under the 250-line trigger. It is not a criticalPaths file and no invariant behavior changes.

Diagrams: none (single-component).

Open questions: none.

Lint (ticket-lint --graph --spec): no errors. Remaining warnings are `sibling-overlap` on `commands/manage.md` and `commands/upgrade.md` with the other port tickets (270, 272-281, 283-285, 289). Those two files are the plan's hub files (rebase agent resolves them), so no edges were added. The `allow.sh` overlaps were removed by rewording.

Self-check items: not run (standard risk, spec-gate runs it).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-303-port-mutation-items.md
risk: standard
questions: 0
