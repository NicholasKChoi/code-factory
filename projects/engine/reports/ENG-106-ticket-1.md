# ENG-106 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-106-spec-gate-for-standard-tickets.md

Title: Run spec-gate on standard tickets again. Chore, component commands, Risk low, ~0 business-logic lines (prompt prose and CHANGELOG), Depends on none, On merge none, Source GitHub issue #150.

Scope: reverse the high-only part of cfb8965 so spec-gate runs on `standard` and `high` and `low` keeps the lint-only spec check. Places found by grep at origin/main: `commands/manage.md` (Gate order row, Spec check paragraph, Risk and model choice sentence, Lean "Gates on a low row"), `agents/spec-gate.md` description (item 16 stays high only), `agents/ticket.md` Lint section, `CHANGELOG.md` Unreleased (existing high-only entry must not contradict the new one). The ticket also tells the implementer to re-grep commands, agents, pipelines, references, templates, README, and script comments. `scripts/next.sh` keys on report files, not risk, and looks to need no change.

Criteria: tiers agree across manage.md, spec-gate.md, and ticket.md; CHANGELOG states the reversal; Chore rule (no script or test assertion changes, no prompt-wording tests); no INVARIANTS regressions.

Diagrams: none (single-component).

Open questions: none. I judged owner confirmation unnecessary because the issue is the maintainer's own, with measured evidence and a stated edit. The ticket states it reverses cfb8965.

Notes:
- The discovery report `discovery/standalone-2026-11-18-9.md` does not exist in the project dir. I read the issue body with `gh api repos/NicholasKChoi/code-factory/issues/150`, because `gh issue view` fails on the classic-projects deprecation.
- Lint: `ticket-lint.py --spec` exits 0. Its first run flagged `Invariants: none`, so the field now reads "Rules agree across agents".
- Spec-gate items 1 to 15 self-check: 1 ok, 2 ok, 3 ok, 4 changed (lint caught it), 5 n/a, 6 ok, 7 ok, 8 ok, 9 ok, 10 ok, 11 ok (docs are the scope), 12 n/a, 13 ok, 14 ok, 15 ok.
- Overlap with open tickets: not checked in detail (no other open ticket found touching the spec-check text in the quick grep).
- No scratch checkout was made.
