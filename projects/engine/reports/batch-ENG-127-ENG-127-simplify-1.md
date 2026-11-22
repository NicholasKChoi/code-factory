# Simplify report: ENG-127

Branch: eng-127-rule-exceptions-designed-out-or-scripted (tip f4d8362). Nothing pushed.

Read references/common.md, the style sources, and LESSONS.md. Invoked /simplify with the Skill tool in the task checkout. The diff (HEAD~1) is prose only: CHANGELOG.md, agents/spec-gate.md item 17, agents/ticket.md, commands/manage.md. I applied the four angles (reuse, simplification, efficiency, altitude) by hand on that diff instead of spawning the four review agents.

Findings:
- The ticket.md and spec-gate.md statements of the exception rule overlap, but each is the only statement its reader loads. Under the brief's rule that a rule or pointer sentence in agents/ is never deleted or merged, they stay.
- The wrapped lines in the Lint paragraph and manage.md brief are formatting only.
- There is no code, so there are no efficiency or reuse findings. No unit tests were needed or run.

Result: nothing to trim, no commit.

simplify-proof: eng-127-rule-exceptions-designed-out-or-scripted no-change /simplify reviewed the ENG-127 diff (prose only, each rule sentence the only copy its reader loads) and changed nothing.
