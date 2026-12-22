# ENG-269 spec gate 10

Base origin/main (f04bd5d). `code-repo.sh` and `ticket-lint.py` ran. Lint has no errors; every warning is `sibling-overlap`.

## Checked and fine

- The previous gap (spec-gate 8, ENG-312 order) is closed. ENG-312 is in Depends on, its commit f04bd5d is on origin/main, and Scope item 3 has the implementer read `docs/guide.md` "Where state lives" against the port. The paragraph at `docs/guide.md:157` says "the plugin's `code-repo` script" with no extension. Its resolution order, empty stdout, fatal text on stderr, and non-zero exit match the `.sh` and the model cases. A review-checked criterion covers the paragraph.
- Search for `code-repo.sh` at origin/main in `commands/ references/ agents/ pipelines/ docs/ templates/ README.md` finds only `agents/spec-gate.md`, `agents/ticket.md`, `commands/manage.md`, and `commands/upgrade.md`. This matches Scope.
- `drive-loop.sh` line 156 (`plugin_files`), the line 83 comment, and the line 214 call line are as the ticket describes.
- Earlier checks from gate 8 still hold: grounding, resolver-based Python and hook callers, header `Exit 128:`, Risk `high` through `lock.sh`, one test criterion per caller, no open questions, and `On merge: none`.

## Notes

- ENG-312 has no row in TASK-GRAPH.md at this point (its ticket file exists and the commit is integrated), while ENG-269's row lists it under Depends on. Lint does not flag this. The manager may want to drop it from the row or restore the row.
- Sibling-overlap warnings (ENG-275, 276, 278, 279, 280, 281, 285, 292, 297 and others) are single-line name changes in shared prompt, test, and doc files. They rebase mechanically. ENG-285 also names `docs/guide.md`. If it edits the same paragraph, it is a plain merge conflict, not a contradiction.

## Verdict
verdict: READY
