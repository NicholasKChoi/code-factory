# ENG-280 ticket report (re-spec 1)

File: `tickets/ENG-280-port-merge.md`

Summary: Port `merge.sh` to `merge.py` (scripts, M7, high risk, LOC 220). The spec-gate had one `[mechanical]` gap: item 6's catch-all rename rule would have rewritten `test_python_allow_rules_migration.py`. That test's `merge.sh` rows pin frozen migration 020's old-name input and must keep the name.

Changes:
- Item 6 now excepts that file from the catch-all rename.
- Out of scope lists the file and its `merge.sh` rows.
- Appended `## Re-spec 1`.

Pattern search: `git grep -l merge.sh origin/main -- tests migrations` finds `test_allow.py`, `test_automerge.py`, `test_checkout.py`, `test_merge.py`, `test_next.py` and `test_python_allow_rules_migration.py`. The first five are already listed in item 6 and the sixth is now excluded.

Lint: `ticket-lint.py --graph --spec` reports no errors. I filtered out the `sibling-overlap` warnings. The spec-gate already judged them acceptable (hub-file edits to different lines, with "edit after rebasing" in Scope).

Diagrams: unchanged (the `run` flowchart). Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-280-port-merge.md
risk: high
questions: 0
