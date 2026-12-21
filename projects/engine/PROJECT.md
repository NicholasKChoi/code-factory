---
# Project profile for code-factory. Created by /code-factory:manage <slug>.

slug: engine
title: code-factory engine
idPrefix: ENG                     # ticket ids are <idPrefix>-<NNN>
branchPrefix: eng                 # task branches are <branchPrefix>-<nnn>-<slug>
owner: "NicholasKChoi"                    # human who answers design questions and reviews PRs
components: [commands, agents, pipelines, scripts, migrations, templates, bot, hook]  # bounded list of components tickets may name

stackMarker: cf-stack             # HTML marker that delimits the stack footer
reworkCap: 3                      # reworks per task before a human-stop
respecThreshold: 2                # reworks citing the same criterion, or 2 distinct gates, before re-spec
questionBoard: true               # true: every mode files owner questions on QUESTIONS.md (Discord bot), not polls
driveOnAnswer: true               # true (needs questionBoard): an owner answer starts scripts/drive-loop.sh
maxOpenQuestions: 5               # board items open at once; board.py queues the rest (handoffs and repros
                                  #   always post), and stages size their questions to the free slots;
                                  #   none or 0: no cap
questionBot: auto                 # auto: the manager starts the bot; manual: the owner runs the bot and
                                  #   the manager never starts it
designQuestions: chat             # board: milestone stages 0 criteria to 2b design questions ask per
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

Keep the code-factory plugin's commands, agents, pipelines, scripts, hook and Discord bot correct and
consistent with each other, and fix the factory problems that sessions, retros, and GitHub issues from
the repos using it surface.

The owner-facing surfaces are product, not just plumbing: the Discord question bot (board items,
answers, slash commands, read on a phone), the Claude Code commands, and the prompt footer. Their
usability is in scope, not only their correctness.

## Decisions

<!-- Owner answers that span components and that no design doc states, one line each with the date.
     Answers about one ticket go into that ticket; answers about contracts go into the milestone
     design. No ticket keys, PR numbers, or history. `run` deletes a line once a design doc states it. -->

- 2026-12-21: The manager prompt is held to byte caps in `tests/acceptance/test_load_budget.py` (core manage.md 55 KB, each references/manage/ file its own cap, 125 KB in all, 100 KB for a drive pass); a cap is raised only by an owner decision.
- 2026-11-23: plugin scripts are stdlib-only Python (no third-party library such as pydantic); they read REPO.md, PROJECT.md, and state JSON with hand readers that reject any form they do not know, which stands in for common.md Input validation's schema-library rule.

## Open questions

<!-- Decisions the owner has not made. Agents must not answer these with an invented constant. -->

None yet.

## Out of scope

<!-- This project's non-goals. Non-goals for the whole repo go in CONTEXT.md. -->

- Code in the repos the factory runs on (WOTR and others); fixes there belong to their own projects.

## Notes

<!-- Anything a manager or agent needs that is not an invariant, a milestone, or a ticket. -->
