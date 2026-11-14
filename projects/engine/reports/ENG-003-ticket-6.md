# ENG-003 ticket report 6 (re-spec 5)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-003-checkout-sh-task-fetch-remove.md

## Summary

ENG-003, "Add checkout.sh with task, fetch, and remove (clone-based task checkouts)", component `scripts`, Feature, Risk high, about 320 business-logic lines, depends on ENG-001 (integrated before start). Re-spec 5 makes the ticket match the amended design/M1.md Contracts "Edge rules". Changes are limited to that delta:
- Scope: the respec 3 "rules the design leaves open" block is now "(respec 5) Edge rules, per design/M1.md". `task` exits 2 when `<root>/<branch>` or any ancestor below `<root>` is a file or symlink. This is checked with the args, before any fetch, and the path is left intact.
- Only a task-tagged clone at `<root>/<branch>` is a branch source; every other kind counts as absent. A legacy worktree there is exit 5 before any change. `fetch` checks all listed branches with the args, so it fetches nothing; `task` creates nothing and leaves an existing checkout unchanged. This replaces the earlier rule that "branches before it are already fetched".
- A `<base>` that begins `origin/` is the origin form. Anything else, `main` included, is a bare name that follows the source rule.
- A new exit 5 message rule: stderr names `/code-factory:upgrade` and `bash '<checkout.sh>' convert '<FACTORY_DIR>'`.
- Source line: now cites the design's edge rules.
- Criteria tagged `(respec 5)`:
  - The file/symlink criterion now also covers an ancestor.
  - The source-kinds criterion now also covers a file and a symlink.
  - New criteria cover: legacy-source exit 5 before any change (the `fetch` case, with no earlier branch fetched, and `task` create and repeat); the exit 5 message naming both remedies; `main` as a bare-name base.
- The `task` diagram now runs the file/symlink/ancestor and legacy checks before the origin fetch.
- Kept unchanged: all earlier re-spec content. That includes the `remove` file/symlink fill (exit 2), which the design's `remove` table still does not cover.

## Diagrams

- Data-flow flowchart: unchanged.
- `task` read/act/record flowchart: updated.
- `remove` state diagram: unchanged.

## Lint

`ticket-lint.py` reports no errors.

## Open questions

None.

## Overlap

None new. ENG-004 (scratch, clean) and ENG-005 (convert) reuse the edge rules and the exit 5 message. Scratch's listed-branch legacy check comes from the design, so those tickets should be checked against the same design delta.
