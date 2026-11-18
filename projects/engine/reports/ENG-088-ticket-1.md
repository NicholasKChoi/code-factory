# ENG-088 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-088-simplify-must-run-skill.md (lint passes).

Summary: Chore, component commands, Milestone none, Priority medium, Risk standard, about 15 lines of prose in `commands/manage.md` Batch gate step 2. No dependencies. The simplify brief must require invoking `/simplify` through the Skill tool and a per-trimmed-member proof line in the report. A report lacking the line fails the pass and the manager relaunches simplify. A batch with no trimmed member is exempt. The ticket also covers keeping other statements of the brief consistent and a CHANGELOG entry. The fix is prose only, so the criterion is the prose-only scenario form (base vs changed prose quoted by the implementer).

Diagrams: none (one-line "no diagram required").

Open question (owner): the relaunch bound after a report missing the proof line (once, or another number). The issue says only "relaunch".

Notes:
- The launch-prompt path `reports/discovery/standalone-2026-11-17-5.md` does not exist; the report is at `.claude/code-factory/discovery/standalone-2026-11-17-5.md`.
- The issue evidence (WOTR run log) is not readable here; the cause rests on the issue text and the step 2 prose at origin/main, which has no proof requirement or failure rule.
- Unverified assumption listed: a general-purpose subagent can invoke `/simplify` and quote its output.
- No overlap found with open tickets (ENG-060 and ENG-063 touch other parts of step 2: recheck and update-task skips).
- No scratch checkout made.
