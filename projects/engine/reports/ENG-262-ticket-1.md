# ENG-262 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-262-verdict-agent-list-stale.md

Summary: Chore, component references, Milestone none, Priority medium, Risk standard, ~10 LOC, no dependencies. Prose only: `references/common.md` Verdict block (opening paragraph and the "these eight agents" bullet) and the `commands/manage.md` Rules missing-output bullet name babysitter and rebase (matching `scripts/verdict.py` WORDS). manage.md edit must be size-neutral (byte size at or below base, now 51522 against a 55000 cap); the implementer checks how babysit.py, rebases.py and prs.md handle an unparsed report so the common.md bullet stays true for those two agents. Criteria: the two prompt edits (review-read), the size and load-budget/allow-coverage tests, a recorded search for other statements of the count. No test pins this wording.

Diagrams: none required. Open questions: none.

Lint: no errors. Warnings: sibling-overlap with ENG-261 on `README.md` and `commands/manage.md` stands. ENG-261 only searches those files for statements it might make untrue and edits `agents/planner.md`, so the two do not edit the same section. review-only warnings are on prompt-text criteria, which keep their review-checked form.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-262-verdict-agent-list-stale.md
risk: standard
questions: 0
