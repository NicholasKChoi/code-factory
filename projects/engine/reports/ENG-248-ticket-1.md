# ENG-248 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-248-manage-load-state-script-pointers.md`

Summary: "Point manage.md's load-state sections at script headers". Type Chore (launch Type kept; the ticket changes no behavior), component commands, Milestone M6, Risk standard (the Invariants field lists adjacent entries; the plan sets standard), no dependencies, On merge none, LOC estimate 0 (prose only, at least 7,000 B removed from about 29,800 B). Scope covers Load state, New project, Manager lock, Files, Driver handoff, and Question board of `commands/manage.md`. Each passage that restates a script header (`pass-context.sh`, `agent-cap-guard.sh`, `state-version.sh`, `upgrade-plan.sh`, `lock.sh`, `driver-handoff.py`, `question-bot.sh`, `bot/board.py`) becomes a pointer, and the manager's action per output stays. Cuts are conditional on the header stating the rule and on no other file holding the only statement of it. Criteria: section byte delta of at least 7,000 B, the existing `test_load_budget.py` and `test_allow_coverage.py` passing, each cut backed by its header, each manager action kept, rules stated once, headings and cross-references still resolving. Only those two tests read `manage.md`, and neither asserts wording, so no test change.

Diagrams: none (single-component, no diagram required).

Open questions: none.

Not linked as a GitHub issue: the plan ties #308 to the whole milestone, not this outline, so Source does not carry `GitHub issue #308`.

Lint: `ticket-lint.py --graph --spec` exits 0. Warnings that stand:
- `sibling-overlap` with ENG-247 on `commands/manage.md`. The file is a `hubFiles` entry, and the two tickets edit disjoint sections per the plan's ownership table.
- `sibling-overlap` with ENG-249 on `commands/manage.md`, `README.md`, `docs/guide.md`, `scripts/run-pass.py`, and `tests/acceptance/test_allow_coverage.py`. This ticket names the last four only as cross-references and a test to keep green, and edits none of them. I did not read ENG-249's Scope; the overlap on `manage.md` is disjoint sections, as for ENG-247.
- `review-only` on the prose criterion: expected for a prompt-prose Chore, which may keep the review-checked form.

Self-check items 1 to 15 and 17 not run: Risk is standard, so spec-gate runs them.

Overlap with other tickets: none that this ticket deletes or replaces.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-248-manage-load-state-script-pointers.md
risk: standard
questions: 0
