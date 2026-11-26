# ENG-158 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-158-guide-gates-tree-record.md

Docs ticket, Component scripts, Milestone none, Risk low (CONTEXT.md does not name docs/guide.md as authoritative for a contract), about 1 table cell, no dependencies, On merge none.

Doc touched: `docs/guide.md`, component table row `GATES`. Code described: `scripts/tree-record.sh` (header contract), called from `agents/implementer.md` and `agents/acceptance-test.md`. Claim missing: the row omits `tree-record.sh`.

Criteria: row names the script and its callers matching the script header; every script the gate agents call by name is in the row (checked: checkout.sh, code-repo.sh, run.sh, serve.sh, ticket-lint.py, tree-record.sh); no code or agent changes; no invariant regressions.

Searched docs/ and README.md for other mentions: none. Diagrams: none required. Open questions: none. No overlap with open tickets. Invariants field lists three entries lint required because Scope names code paths that are only read.

ticket-lint.py --spec origin/main: passes (after adding the invariants).
