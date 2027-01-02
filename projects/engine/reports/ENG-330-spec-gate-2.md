# ENG-330 spec-gate report 2

Read at origin/main. The ticket-lint run gave no error and one warning (criterion 12, review-only). That criterion is a prompt and doc consistency check, so review may confirm it. The scope names (`WRITERS` in brief.py and start-pass.py, `ghapi._pages`, `discovery.open_issues` and `new_issue`, the `run-pass.py` item line, `commands/plan.md` step 1, the `agents/discovery.md` Issues bullet, and the `allow.py` `discovery` entry) all exist and match what the ticket quotes. Contracts match design/M8.md C1. Risk `high` is correct because the ticket touches a security gate.

## Notes

- `design/M8.md` is in PROJECT_DIR and not on origin/main. That is fine for a project design doc.
- The `start-pass.py` change means a permission lookup that fails gives the existing "without write access" Stopped message. That is consistent with fail-closed.

## Spec gaps

- Docs - `pipelines/discovery.md` line 26 (`uncovered ... # open issues above <above> no backlog line, ticket, or board item names`) and lines 14-16 (`standalone` is due as soon as an open GitHub issue is numbered above its watermark) become untrue once `uncovered` and `due` list only trusted issues. The ticket's doc search covered `docs/`, `README.md`, and `references/` but not `pipelines/`, and it lists no edit there. An implementer would leave it stale. Fix: add `pipelines/discovery.md` to the Docs list in Scope, saying the `uncovered` comment and the `due` sentence name trusted (write-access) issues only. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
