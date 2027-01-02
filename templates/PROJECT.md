---
# Project profile for code-factory. Created by /code-factory:manage <slug>.

slug: my-project
title: My Project
idPrefix: PRJ                     # ticket ids are <idPrefix>-<NNN>
branchPrefix: prj                 # task branches are <branchPrefix>-<nnn>-<slug>
owner: ""                         # human who answers design questions and reviews PRs
components: []                    # bounded list of components tickets may name

stackMarker: cf-stack             # HTML marker that delimits the stack footer
reworkCap: 3                      # reworks per task before a human-stop
respecThreshold: 2                # reworks citing the same criterion, or 2 distinct gates, before re-spec
questionBoard: false              # true: every mode files owner questions on QUESTIONS.md (Discord bot), not polls
driveOnAnswer: false              # true (needs questionBoard): an owner answer starts scripts/drive-loop.py
maxOpenQuestions: 5               # board items open at once; board.py queues the rest (handoffs and repros
                                  #   always post), and stages size their questions to the free slots;
                                  #   none or 0: no cap
questionBot: auto                 # auto: the manager, file, and drive start the bot; manual: the owner runs
                                  #   the bot and none of those commands starts it
designQuestions: board            # board: milestone stages 0 criteria to 2b design questions ask per
                                  #   questionBoard; chat: they ask in chat, and a drive stops before them

strongModelTriggers:              # any hit => ticket risk is high (strong model for implementer and review)
  # Not triggers alone: docs, data snapshots, dependency/config upgrades, dead-code deletion, UI styling, test-only.
  - changes behavior an invariant in INVARIANTS.md guards
  - changes an existing core control loop or state machine
  - changes an existing public schema, API, or cross-component contract that current callers depend on
    (a new contract the design doc already specifies, with exact names, does not count)
  - concurrency, or the order of operations a result depends on
  - estimated over 250 lines of business logic (UI components, tests, generated or schema JSON, and data excluded)
---

## Purpose

<!-- Two or three sentences: what this work stream delivers and for whom. -->

## Decisions

<!-- Owner answers that span components and that no design doc states, one line each with the date.
     Answers about one ticket go into that ticket; answers about contracts go into the milestone
     design. No ticket keys, PR numbers, or history. `run` deletes a line once a design doc states it.
     The one exception is an owner's hold on merging: `- merge hold <ticket or milestone ids>: <why> (owner, date)`. -->

## Open questions

<!-- Decisions the owner has not made. Agents must not answer these with an invented constant. -->

## Out of scope

<!-- This project's non-goals. Non-goals for the whole repo go in CONTEXT.md. -->

## Notes

<!-- Anything a manager or agent needs that is not an invariant, a milestone, or a ticket. -->
