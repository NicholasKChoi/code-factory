# ENG-171 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-171-merge-pass-retries-open-prs.md

Bug, component scripts, Milestone none, Risk high, about 220 business-logic lines, no dependencies. ticket-lint with --spec exits 0 with no warnings.

Design choices not stated in the backlog item:
- Shared parser: new scripts/declines.py, used by `merge.sh decline` and `next.sh`.
- Head memory: `next.sh` has no gh read and decline lines carry no head today. `merge.sh decline` gains an optional trailing `<head>` argument that is appended to the line. The final classes (risk, gate, stale-body) are retried only when the line carries a head and the recorded `openPRs.<PR>.headSha` differs. A final decline with no head is never retried.
- Placement: the `merge` pick comes after the standalone `run` picks and before lean `drained`, `wait`, and `continue`, so it cannot starve other work.
- Termination: a repeat decline of the same class logs nothing, so the drive loop sees no change and stops.
- Not retried (Out of scope): checks-failed, no-head, and PRs with no decline line.

Diagram: one flowchart (decline logs, graph, and checkpoint flow into next.sh, which picks merge for the manager).
Open questions: none.
Overlap with open tickets: none found.
Check items 1 to 15 and 17: not run, because the ticket is high risk and spec-gate runs them.
Scratch checkout: none made. I read origin/main with `git show`.
Chore or Type change: none. The launch Type was Bug and the written Type is Bug.
Docs line: `docs/guide.md` Answering questions from Discord. No Proposed docs item.
