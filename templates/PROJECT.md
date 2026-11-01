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
questionBoard: false              # true: unattended modes file owner questions on QUESTIONS.md (Discord bot)

strongModelTriggers:              # any hit => ticket risk is high (strong model for implementer and review)
  - touches an invariant in INVARIANTS.md
  - changes a core control loop or state machine
  - changes a public schema, API, or cross-component contract
  - concurrency or ordering
  - estimated over 150 lines of business logic
---

# Project notes

<!-- Anything a manager or agent needs that is not an invariant, a milestone, or a ticket. -->
