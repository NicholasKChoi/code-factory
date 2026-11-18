# ENG-088 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-088-simplify-must-run-skill.md (ticket-lint passes, exit 0). Read at origin/main aa5e663.

Summary: "batch gate simplify agent must run /simplify and prove it". Chore, component commands, Milestone none, Risk standard, about 25 lines of prose in `commands/manage.md` Batch gate step 2 (raised from 15). No dependencies. Folded in:
- Owner answer Q103 (gap 1): one relaunch per Batch gate, with an `issue:` logged as in the rerun-once rule. If the relaunch also fails, the whole batch stops: every task stays `tested`, nothing is pushed, and the cause goes under Needs you (on the board). This is now in Scope and criterion 4, and the open question is deleted.
- Gap 2 (relaunch vs rebase chain): the relaunch covers the members from the lowest trimmed member lacking proof up to the top of the batch, using the same fork-point and rebase order. Members below that point are untouched. Earlier trim commits stay. `/simplify` runs again only in the members that lack proof, and the other members in the range are only rebased. Tips are recorded after each simplify run, on the stopped path too, so each row's `branchTip` matches its checkout. Criteria 5 and 6 cover this.
- Gap 3 (self-attestation): the proof line quotes the skill's output. When the skill printed none, the line either names the trim commit SHA or states "no change" and names the skill. The manager checks that a named SHA exists on the member's branch, and a SHA that does not verify counts as a missing line. This is criterion 3.

The prose-only scenario criterion (1) now uses three members and checks the relaunch range and the stop. Changed criteria are tagged (respec 1). `## Re-spec 1 - 2026-11-17` is appended.

Diagrams: none ("no diagram required" line kept; one bounded retry inside an existing step).

Open questions: none.

Overlap: none. The only other open ticket is ENG-091 (commit badges), which does not touch step 2. ENG-060 is discarded and ENG-063 is integrated.

Notes:
- Risk is left at `standard`, as spec-gate 2 judged. The relaunch adds a retry and a stop path to the Batch gate, which is arguably a core control-flow change. If spec-gate raises it to `high`, the untested-hotspot rule would require a report-checking script, which this ticket lists as out of scope.
- Quoted base text ("run `/simplify` in each task checkout", "Record the new tips") still matches origin/main.
- No scratch checkout was made.
