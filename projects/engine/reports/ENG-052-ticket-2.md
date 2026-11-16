# ENG-052 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-052-state-commit-after-final-summary-writes.md

- Scope dictates the order: closing board check, stale-body sweep, build message, `ended` line, state commit, `$L release`, return message.
- The wave commit and the stale-checkpoint milestone commit at pick time are out of scope: both are mid-session, not the mode-end commit, and neither contradicts the order.
- Criterion 3 is now a rule: every statement in `commands/` of when the mode-end commit happens agrees with the one place that states it. Criteria 1 and 3 are tagged `(respec 1)`.
- A `## Re-spec 1` section is appended.
- ticket-lint.py passes with no output.
- No diagram, no open questions, no overlap with other tickets.
