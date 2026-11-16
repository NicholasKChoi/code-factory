# ENG-044 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-044-stacked-sync-lower-rework-copies.md
Branch: eng-044-stacked-sync-lower-rework-copies. Lint: clean.

Summary: Chore, component scripts, risk standard, ~40 LOC, no dependencies, On merge none. Covers the stacked case left open by ENG-036 (BACKLOG line 14). When both origin/lower and origin/upper moved and both task checkouts have local-only commits, the upper sync replay carries copies of the lower's rework commits, and Batch gate step 2's `rebase --onto <lower> <fork> <upper>` has to drop them. A read-only experiment at the base showed git drops a plain cherry-picked (patch-identical) copy. A copy whose patch-id differs (changed context) was not run. The ticket adds an acceptance test in tests/acceptance/test_checkout.py for both sub-cases, and a post-rebase check in commands/manage.md step 2 that stops (task stays `tested`, nothing pushed, Needs you) if a duplicate remains. It also adds a CHANGELOG entry. checkout.sh is out of scope.

Diagram: one flowchart (crosses the manager and checkout.sh).
Open questions: none.
Overlap: none with open tickets. The other ENG-036 backlog items (step 4 message, replay own-commit check) are named out of scope. Note: main-checkout files were not read; everything was read at origin/main.
Scratch checkouts: none made.
