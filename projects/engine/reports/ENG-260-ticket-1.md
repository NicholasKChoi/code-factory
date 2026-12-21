# ENG-260 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-260-checks-evidence-head-length.md

Summary: Bug, component scripts, standalone, priority low, risk standard (adjacent invariants: Merging stays gated, Rules agree across agents), about 5 LOC, no dependencies. Cause: the head check in `scripts/checks-evidence.sh` accepts `{7,64}` while `scripts/merge.sh`, `scripts/declines.py` `_HEX`, `rebase.sh` and `babysit-start.sh` all take `{7,40}`; GitHub's `headRefOid` is 40 digits. The fix narrows it to 7-40, so a longer head takes the existing exit-1 "no current head" path. Criteria: a regression test with a 64-digit head (fails at the base, which proceeds to the CI check), boundary rows at 7, 40 and 41 digits, and existing assertions kept. The `Docs:` line points at `commands/manage.md` Auto-merge. No doc states the 64 limit.

Diagrams: none (single-component).
Open questions: none.
Overlap: lint warns `sibling-overlap` with ENG-252 and ENG-256. ENG-252 lists the script as out of scope, and ENG-256 only calls it, so neither edits it and the tickets can run in parallel. The warning stands. No overlap with ENG-259.

Checks run: `ticket-lint.py --graph --spec` exits clean apart from those two warnings.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-260-checks-evidence-head-length.md
risk: standard
questions: 0
