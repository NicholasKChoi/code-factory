# ENG-167 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-167-rebased-pr-restarts-babysitting.md
Type Bug, Component commands, Milestone none, Priority high, Risk high (changes an existing control loop and the order of operations after a push). LOC about 40, prose only, in `commands/manage.md` (Rebases, Mode `babysit`, Batch gate step 4 wording). Depends on none.

Summary: after a Rebases push, `commands/manage.md` records the new head and starts no babysitting. The open-PR pass takes only `milestone=none` rows. A rebased milestone PR therefore has no Auto-merge caller left. The ticket has the manager restart babysitting at the lowest pushed child when `babysit` is true, without a second walk on a PR already being walked, and with merging only through Auto-merge and its Head pin.

Decisions:
- Chose the restart-babysitting direction. Letting the open-PR pass take milestone rows contradicts its "never auto-merges a milestone PR" rule, so it goes to an `owner:` open question as a design follow-up.
- Chore budget: no count change. `scripts/run-pass.py` counts every `in_review` and `awaiting_merge` row by design. `commands/manage.md` already excludes a PR that qualifies, and a re-checked PR now merges or stays counted.
- Out of scope: a PR declined `checks-pending` or `checks-failed` that is never rebased; `babysit: false`; `agents/rebase.md` (ENG-166 owns it).

Diagram: a Mermaid read/act/record flowchart.

Risk caveat: the fix is prose only and `high` risk, so spec-gate's "Untested hotspots" item may object. The criteria use the prose-only form (a concrete scenario plus base and changed prose quotes). No script holds the decision. I found no decision worth moving into code, because the restart is just "each pushed child, lowest first".

Lint: no errors. One warning: Open questions is not `none`, which is the intended `owner:` question.

Overlap: none found with open tickets. ENG-166 edits only `agents/rebase.md`.

No Proposed docs item: the `Docs:` line names `commands/manage.md` Rebases and Mode `babysit`, and `docs/guide.md` PR row.

Checkouts: none made.
