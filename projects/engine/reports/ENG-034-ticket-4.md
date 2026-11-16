# ENG-034 ticket author report 4 (re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-034-update-pr-stale-risk.md

## Summary

ENG-034 "Rewrite update PR bodies pushed before a non-fast-forward stop" (Bug, agents, Risk high, about 45 prose lines). It now depends on ENG-031 and ENG-033, matching the TASK-GRAPH row. Folded in from spec-gate-3:
- **Gap 1 (overlap with ENG-033):**
  - Context now states that ENG-033 edits the same Batch gate step 4 sentences: the blockers-before-push clause and the non-fast-forward clause, which in its end state cover batch members only. I checked ENG-033's current ticket text, Scope bullet "Human-stop in the same batch".
  - The step 4 Scope bullet reads step 4 at ENG-033's end state, which includes ENG-031's. It keeps ENG-033's batch-members-only restriction.
  - The wrong "other parts of this step" sentence is corrected: ENG-031 edits other parts of step 4, and ENG-033 edits this same sentence range.
  - Criterion 9 (respec 3) now diffs against ENG-033's end state and checks that the batch-members-only wording survives.
- **Note (deleting files for merged or closed PRs):** a new Scope bullet and a new criterion, both (respec 3). At each retry point (tech-lead return, each Batch gate entry, each Auto-merge consideration), the manager reads the PR's state before it PATCHes. If the PR is merged or closed, it deletes that PR's stale-body files by exact path, logs the closure, and sends no PATCH. A file whose PR closed between checks is therefore deleted at the next Batch gate entry. The diagram's "PR merged or closed" node now says it is seen at a retry point.
- **Re-spec 3 section:** appended. ticket-lint exits 0.

## Diagrams

The existing read/act/record flowchart is kept. One node label changed.

## Open questions

none

## Overlap

- **ENG-033:** declared as a dependency. ENG-034's step 4 hunk sits on top of ENG-033's.
- **ENG-031:** an existing dependency. It covers tech-lead step 3 and Batch gate step 4's other parts.
- **No other overlap found.**

## Checks

- **Step 4 wording:** the step 4 sentence range ("A non-fast-forward rejection is a human-stop too" through "stays `tested`") matches at origin/main and at the ENG-031 branch tip, 341ba91.
- **ENG-033 end state:** ENG-033 is unwritten code, so its end state was read from its ticket.
