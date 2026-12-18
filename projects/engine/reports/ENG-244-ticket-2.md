# ENG-244 re-spec 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-244-drive-end-lock-status-once-per-project.md

Folded in the one mechanical gap. The Scope Tests bullet now names the `summarize` stub in `tests/acceptance/test_drive_end_sweep.py`. It must accept and forward the new optional argument, and every other assertion in that file keeps its expected value. The hung-lock test copies the script into a scratch plugin tree, as the failed-lock test does. No criteria changed, so no `(respec 1)` tags. A `## Re-spec 1` section was appended. Lint shows the earlier `review-only` docs warning, and now two `sibling-overlap` warnings, with ENG-242 and ENG-243, on `docs/guide.md`. I left them standing: this ticket edits `docs/guide.md` only if the sentence on `drive-end.py` failing or being slow became untrue, which is a small, separate passage. A merge conflict there is minor, and the manager can add a Depends on if it prefers.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-244-drive-end-lock-status-once-per-project.md
risk: standard
questions: 0
