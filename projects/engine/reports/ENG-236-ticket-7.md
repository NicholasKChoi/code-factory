# ENG-236 ticket report 7 (re-spec 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-236-refresh-checks-failed-prs-after-base-moves.md

Cause of the bounce: the byte budget was a no-growth rule written for a zero-headroom `MANAGE_LIMIT`, and told the implementer to lower the constant.

Changes (folded in as Re-spec 3, tagged `(respec 3)`):
- Depends on is now `ENG-234, ENG-238`. The Scope grows `commands/manage.md` and draws on the headroom ENG-238 sets, so ENG-238 must run first.
- Scope Byte budget bullet: `manage.md` ends at or under `MANAGE_LIMIT` as ENG-238 leaves it. The ticket does not edit `MANAGE_LIMIT` or the budget test. The "lower the constant" instruction and the no-growth rule are gone. Item 1 stays short and items 4 and 5 point at the `merge.sh` header.
- Ordering bullet: the shared-budget no-growth reasoning is dropped. No dependency is added for shared files alone (hubFiles misread, #322).
- The no-growth criterion is replaced by an at-or-under-`MANAGE_LIMIT` criterion. It also requires `MANAGE_LIMIT` to be unchanged and the budget test to pass.
- Base `manage.md` is 175132 bytes, equal to `MANAGE_LIMIT` at origin/main, so the ticket cannot pass without ENG-238.

Lint: no errors. Warnings:
- `sibling-overlap` with ENG-225, 226, 227, 228, 233 and 239 over `commands/manage.md`, `docs/guide.md` and `tests/acceptance/test_load_budget.py`. These are the spurious hubFiles-driven warnings (#322). ENG-239 already depends on ENG-236, and the other edits are in separate sections. The ticket only names the budget test to say it is not edited.
- A `review-only` warning on the criterion about doc and prompt text. That text cannot be run by a test, so it keeps its review-checked form.

No docs proposal, since this is not a Bug re-spec with a new `Docs: none`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-236-refresh-checks-failed-prs-after-base-moves.md
risk: high
questions: 0
