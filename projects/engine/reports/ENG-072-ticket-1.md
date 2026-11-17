# ENG-072 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-072-needs-spec-routing-latest-reports.md (lint clean)

Summary: Bug, component scripts, Milestone none, Priority medium, Risk high (changes a state-machine pick rule in next.sh that drives drive-loop; adjacent to the Merging stays gated invariant). About 40 business-logic lines, no dependencies, well under the size limit. Root cause: `scripts/next.sh` `regate` compares the independent `<n>` counters of ticket and spec-gate reports, so two re-specs between gates leave ticket `<n>` above gate `<n>` after a later bounce and next.sh forces a `run` for a row that waits on the owner. Second cause: `commands/manage.md` Owner answers (Affects one ticket) passes only the answer, dropping the latest spec-gate report's unfolded gaps. Scope fixes the decision to compare which latest report is newer, folds pending gaps into the owner-answer re-spec, updates the Mode next sentence and the next.sh comment, adds acceptance cases in tests/acceptance/test_next.py and a CHANGELOG entry. Criteria cover stdout forms, exit codes (0, 2), callers per exit, and that no allow.sh rule is added (unchanged, unallowed).

Diagram: state diagram of the needs_spec row transitions.

Open questions: none. Unverified assumption listed: report recency signal (mtime or state-branch commit order) survives a clone/pull; the implementer chooses and justifies it.

Overlap: none found with open tickets. The discovery file named in the Source (discovery/standalone-2026-11-16-2.md) does not exist in the project dir; the BACKLOG item text was used.

Scratch checkout: none made; no criterion command needed a mutation run.
