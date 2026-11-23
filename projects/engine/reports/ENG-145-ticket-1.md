# ENG-145 ticket report 1: no ticket written, needs a design decision

Verdict: I wrote no ticket file. The item needs decisions only the owner or a designer can make, and one of its premises does not hold in the code. Read at `origin/main` after `git fetch`.

## Why it is not a ticket

1. **"Default that applies if unanswered" has no mechanism.** `commands/manage.md` Question board says `run`, `drive` and `babysit` never stop for a question: the blocked task waits, and the pass goes on. `bot/board.py` and `templates/QUESTIONS.md` have no deadline, expiry, or auto-answer field. A default needs new state: when it fires (a time, a number of passes, the next drive start), where that is recorded, and who applies it. That is a state-machine and board-format change. CLAUDE.md then requires a `migrations/` entry and a `stateVersion` bump if the board format changes. This is a design question, not a spec line.
2. **The retype does not remove the re-spec cycle.** `agents/review.md` Chore check: a Chore that changes owner-visible behavior or a pre-existing assertion returns NEEDS_SPEC ("it is not a Chore"). Retyped to a Bug, the ticket still needs a re-spec for the `Docs:` line and a regression test that fails at the base (`agents/ticket.md`, `agents/review.md` Bug check). The branch already holds code with no base-failing record, so implement and review rerun. The saving is at most the question wait versus one re-spec, which is not what the backlog item assumes.
3. **The target Types are not symmetric.** `templates/ticket.md`: a Feature never has Milestone `none`, and this ticket is standalone, so "Bug/Feature" is only Bug for a standalone ticket. A retype also changes the pipeline: acceptance-test runs for a Bug and not for a Chore, and the chore budget (`commands/manage.md` Graph) applies to a Chore only. `TASK-GRAPH.md` rows and `next.sh` would have to agree on the new Type.
4. **The owner-attention budget is `PROJECT.md` `maxOpenQuestions`.** It is the only existing cap. The owner's memory note says each question is expensive, so a question for a gap the spec-gate or review could settle themselves (for example by auto-reclassifying when the change is clearly owner-visible) may be the better design. That is a choice for the owner.

## Decisions needed before a ticket (owner or designer)

- owner: when does the default fire (a number of drive passes, a time, or never, so the question just blocks the ticket like any other board item)? Without a default this item is a plain board question and a smaller ticket.
- owner: on a retype, does the ticket keep its branch and go back through implement and review with the Bug rules, or is the work redone?
- owner: should review's NEEDS_SPEC for a wrong Type retype on its own with a log line, when the recommendation is obvious, and ask only when it is not?

## Proposed split once decided

- **ENG-145a (prompts and a script)**: a script under `scripts/` that, given a ticket and a new Type, rewrites the header Type and the graph row consistently (so the decision is tested, not prose), and `commands/manage.md` Re-spec route text for a review NEEDS_SPEC whose only gap is the Type. Needs the answers above first. It touches the Re-spec route that ENG-144 edits, so it would `Depends on` ENG-144.
- **ENG-145b (small, writable now if the owner wants it)**: the "Consider" part. A spec-gate check that a Chore's Scope does not change settings or generated output (for example the output of `scripts/allow.sh`, the case from the ENG-142 review). It edits `agents/spec-gate.md` and `agents/ticket.md`, the files ENG-144 edits, so it would `Depends on` ENG-144 and would be about 15 lines of prose. I did not write it because the item says "consider", and it was not asked for as its own ticket.

## Overlap with open tickets

ENG-144 edits `commands/manage.md` Re-spec route, `agents/spec-gate.md` and `agents/ticket.md`. Both ENG-145 pieces land in the same sections, so either needs `Depends on: ENG-144`. ENG-143 has no overlap that I found.

## Commands run

`git fetch --no-auto-maintenance origin`, plus `git show` and `git grep` reads of `origin/main`. No scratch checkout, no lint run (no ticket file).
