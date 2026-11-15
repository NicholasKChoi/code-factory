# ENG-011 ticket-3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-011-rework-push-owner.md

Folded in spec-gate-2:
1. Invariants now includes "State upgrades are never skipped".
2. Key fixed as `checkpoint.json` `openPRs.<PR>.headSha` (string, absent means unknown, filled once from `gh pr view --json headRefOid`); Scope State format bullet says CONTEXT.md's checkpoint.json key list gains it.
3. Criterion 8 (tagged respec 2): migration (next free number, 006 today), `required: no`, documents the key and that a missing value is filled on first read; CONTEXT.md names `headSha`.

Re-spec 2 section appended. ticket-lint.py: no errors. No open questions, no diagrams changed, no overlap changes.
