# ENG-269 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-269-port-code-repo.md

Summary: "Port code-repo.sh to code-repo.py", Feature, M7, component scripts, about 20 lines of logic. Depends on ENG-264, ENG-266, ENG-268. Covers the model (passes on the live .sh, then both impls), the .py, seven shell caller call lines (checkout, discovery, drive-loop plus ENG-266's literal-path list, lock, locate, pull-main, upgrade-plan), four prompt sites (spec-gate, ticket, manage, upgrade allow-check list), comment and message names (init-state, pull-main, upgrade-plan, reconcile.py and its `code-repo.sh:` message, run-pass.py docstring), tests that name the file (test_upgrade_plan COPIED, test_checkout header test), and the .sh deletion.

Risk: high, not the planner's standard. `scripts/lock.sh` is a REPO.md criticalPaths entry with no `symbols`, so any non-test change applies, and the port edits its call line (lock.sh:187).

Quirk the model must record, found by running the .sh: outside a git repo, or for a nonexistent path, it prints `.` with git's `fatal:` on stderr and exits 0, because `dirname ""` prints `.`. The ticket keeps it and the criteria catch a port that prints an empty line. Follow-up for BACKLOG.md (not written by me): `[follow-up ENG-269] code-repo.sh/.py print "." and exit 0 outside a git repo`.

Diagrams: none (single-component line). Open questions: none. Q1 applied: the reconcile message names `code-repo.py`; the grep found no parser of it, and the ticket tells the implementer to repeat the grep and accept both forms in any reader found.

Lint: one error fixed (Invariants now names "No owner answer is lost", since `bot/` appears in the Scope search text). Warnings left:
- "Depends on ENG-268 has no graph row": the manager adds the row.
- Path warnings for `code-repo.py`, which is the new file.
- sibling-overlap with ENG-267: hub files (manage.md, upgrade.md, test_allow_coverage.py) and shared call-line edits. ENG-268 depends on ENG-267 and this ticket depends on ENG-268, so they are ordered transitively; the lint does not follow that.
- sibling-overlap with ENG-282 (checkout model, tests only): README.md, checkout.sh, and test_checkout.py are named in both. ENG-282 adds new model files, and ENG-283 (the checkout port) depends on this one, so the overlap is mechanical (hub conflicts).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-269-port-code-repo.md
risk: high
questions: 0
