---
# Project profile for code-factory. Created by /code-factory:new-project.

slug: my-project
title: My Project
idPrefix: PRJ                     # ticket ids are <idPrefix>-<NNN>
branchPrefix: prj                 # task branches are <branchPrefix>-<nnn>-<slug>
owner: ""                         # human who answers design questions and reviews PRs
components: []                    # bounded list of components tickets may name

stackMarker: cf-stack             # HTML marker that delimits the stack footer (footer stacking only)
reworkCap: 3                      # reworks per task before a human-stop
respecThreshold: 2                # reworks citing the same criterion, or 2 distinct gates, before re-spec
questionBoard: false              # true: every mode files owner questions on QUESTIONS.md (Discord bot), not polls
driveOnAnswer: false              # true (needs questionBoard): an owner answer starts scripts/drive-loop.sh

strongModelTriggers:              # any hit => ticket risk is high (strong model for implementer and review)
  # Not triggers alone: docs, data snapshots, dependency/config upgrades, dead-code deletion, UI styling, test-only.
  - changes behavior an invariant in INVARIANTS.md guards
  - changes an existing core control loop or state machine
  - changes an existing public schema, API, or cross-component contract that current callers depend on
    (a new contract the design doc already specifies, with exact names, does not count)
  - concurrency, or the order of operations a result depends on
  - estimated over 250 lines of business logic (UI components, tests, generated or schema JSON, and data excluded)
---

# Project notes

<!-- Anything a manager or agent needs that is not an invariant, a milestone, or a ticket. -->
