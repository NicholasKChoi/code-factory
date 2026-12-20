# ENG-257 ticket report 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-257-reconcile-py-run-step-0-and-behind-dedupe.md

The designer dropped the `plugin-changed #<pr>` line from the contract. I deleted the open question, set Out of scope to say the line is dropped from the contract, and appended `## Re-spec 1 - 2026-12-19`. Nothing else changed: Scope already left the plugin-directory check, the `pull-main.sh` call, and the bot restart handoff in the manager's prose. Type, risk (high), dependencies, and the twelve criteria stand, and no criterion was changed, so none carries a `(respec 1)` tag.

`ticket-lint.py --graph --spec` exits 0 with no errors. Warnings left: the `sibling-overlap` set from report 1 (`commands/manage.md` is a hubFiles entry; the other shared names are mentioned, not edited) and `review-only` on the `manage.md` prose criterion, which covers text no test can run. The `open-question` warning is gone.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-257-reconcile-py-run-step-0-and-behind-dedupe.md
risk: high
questions: 0
