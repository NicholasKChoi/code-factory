# ENG-067: Write standalone and docs tickets that touch the same file one after another

- **Type**: Chore
- **Component**: pipelines
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (Paths: agents/**, commands/**, pipelines/**)
- **Unverified assumptions**: none
- **LOC estimate**: 40 (prose in pipelines/standalone.md, pipelines/docs.md, commands/manage.md Mode: run step 0 and the agent-launch rules, agents/ticket.md; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #115; BACKLOG.md item "Standalone ticket stage: write tickets that edit the same file section one after another, not in parallel" (discovery/standalone-2026-11-16-2.md)

## Context

`pipelines/standalone.md` `## ticket` and `pipelines/docs.md` `## ticket` say `run` step 0 launches `code-factory:ticket` for every tagged item "in parallel". Two items that edit the same file section are then specced blind to each other: each reads `origin/<base>` and describes the same text as it reads today, so the second to merge rebases onto a changed section and bounces to re-spec (eight re-spec sections across ENG-033, ENG-034, ENG-054, ENG-056). The change is prose only (no script, migration, or code a test can run) and changes no behavior an owner sees beyond the launch order of ticket agents and a `dependsOn` between two standalone rows that change the same section.

`commands/manage.md` Mode: `run` step 0 (the paragraph after 0.4 that runs backlog intake, then the standalone pipeline's ticket stage, then the docs pipeline's) runs standalone items before docs items and states no launch order. The agent-launch paragraph in `commands/manage.md` ("Launch parallel agents together in one message ...") is a general rule the new order is an exception to.

A sibling ticket written earlier in the same pass is a `draft` row with no branch, so the existing `agents/ticket.md` Explore-first rule for a not-integrated Depends-on (read at its branch tip) has nothing to read; the end state has to come from the sibling ticket's Scope.

`scripts/graph.sh` `add` does not validate `dependsOn`: adding a `draft` Milestone `none` row with `dependsOn=<other draft none row>` succeeds (checked against origin/main in a scratch graph), so no script change is needed. `pipelines/standalone.md` `## delivery` already makes a standalone task `ready` only when every `dependsOn` is `integrated`; that wait is the intended cost of the dependency.

## Scope

Pointers (find the wording by reading, not by line):

- `pipelines/standalone.md` `## ticket` and `pipelines/docs.md` `## ticket`: replace the "in parallel" launch rule with one ordering rule, stated identically in both files:
  - Order: all standalone items first, then all docs items, each group in BACKLOG.md order (the order `manage.md` `run` step 0 already runs the two stages in).
  - Same file: the manager decides it from the files each item names. An item whose files overlap a file named by an item ahead of it launches only after that item's ticket agent has finished, and its launch prompt names the ticket path(s) already written for that file.
  - Disjoint files: items whose named files share nothing with any item still in flight launch in parallel.
  - No file named: the item launches only after every item ahead of it has finished, and every item behind it waits for it, whether or not that later item names a file (it is a barrier).
  - The manager alone decides the order, before each launch, from the files the items name. A ticket agent never detects or reports a same-pass sibling overlap, and the manager never relaunches an agent for one.
  - Sibling paths: the launch prompt names only sibling tickets that got a row (a sibling reported too big or needing a design has its ticket file deleted and is not passed), so a later ticket can only name in `Depends on` a sibling that has a row.
  - Depends on: when the ticket a later agent writes names a sibling in `Depends on`, the manager adds its row with `dependsOn=<sibling id>` (standalone.md's graph-script call gains that cell; docs.md's too).
  - State that this ordering is the exception to `manage.md`'s rule to launch parallel agents together in one message.
- Rework target on branch `eng-067-standalone-ticket-stage-same-file-serial` (tip d343a1e): remove this prose, keep the rest of the branch's change.
  - `pipelines/standalone.md` and `pipelines/docs.md` Launch order: the whole "Overlap found while exploring" bullet, and in the "Depends on" bullet every sentence after the first (the "When that sibling ends with no row ... no row carries a `dependsOn` for an id that has no row" handling, which existed only for the relaunch). Replace them with the sibling-paths rule above.
  - `agents/ticket.md` Explore first: the bullet "When exploring shows the item overlaps a sibling item of the same pass that your prompt did not name, write no ticket and report the sibling it overlaps; the manager relaunches you after ...".
  - `agents/ticket.md` Report back: the added sentence "For an overlap with an unnamed sibling item of the same pass, report the sibling and no ticket file."
  - `CHANGELOG.md` `## Unreleased` entry: the clause saying a ticket agent that finds an unnamed sibling overlap writes no ticket and is relaunched.
- `commands/manage.md`: Mode: `run` step 0 (the paragraph that runs the standalone ticket stage, then the docs one) and Backlog intake if it states launch order: agree with the pipeline files and point to them, which own the rule. The general "Launch parallel agents together in one message" paragraph: name the ticket stage's same-file ordering as the exception, pointing to the pipeline files.
- `agents/ticket.md` Explore first: when the launch prompt names sibling tickets written earlier in the same pass, the agent reads each sibling ticket file (a `draft` row with no branch, so no branch tip to read), takes the end state of the code it changes from that ticket's Scope, and reads `origin/<base>` for everything else; it sets `Depends on` to the sibling when both change the same section, knowing that makes its task wait for the sibling to be `integrated`. It has no same-pass overlap check of its own: the existing overlap bullet (open tickets that delete or replace the code) and Report back stay as at the base. Make the existing Depends-on paragraph and the Write bullet on describing a Depends-on ticket's end state agree with this.
- `CHANGELOG.md` `## Unreleased`: one entry.
- Grep `commands/`, `pipelines/`, `agents/`, `references/` for any other statement that ticket agents for tagged items run in parallel (`pipelines/milestone.md` has its own wave rule for outlines and is not changed) and fix it in this ticket.

**Out of scope:** `pipelines/milestone.md` outline waves; `pipelines/debug.md`; gate parallelism in `manage.md` Mode: `run` (spec-gate, implementer, review); any script change; re-writing the existing tickets named in Context.

ENG-068 also edits `agents/ticket.md` (the Write section) and will depend on this ticket.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) Prose only, no test can run it: for the scenario "two tagged standalone items both name the same file section", the corrected `pipelines/standalone.md` `## ticket` and `pipelines/docs.md` `## ticket` have step 0 launch the second ticket agent only after the first has finished, and tell it the first ticket's path. At the base both files say to launch every tagged item in parallel. The implementer's report quotes the base prose (file and base SHA) and the changed prose.
- [ ] For the scenario "two tagged items name different files", the corrected prose still launches them in parallel.
- [ ] (respec 1) For the scenario "a standalone item and a docs item name the same file, the docs item earlier in BACKLOG.md", both pipeline files state the same order: standalone items first, then docs items, each in BACKLOG.md order, so the standalone item's agent runs first.
- [ ] (respec 1) For the scenario "items A, B, C in order, B names no file, A and C name different files", the corrected prose launches B only after A finishes and C only after B finishes.
- [ ] (respec 2) The manager alone decides launch order from the files the items name: no doc in `commands/`, `pipelines/`, `agents/`, `references/` tells a ticket agent to detect or report an overlap with a same-pass sibling, tells the manager to relaunch a ticket agent for one, or handles a `dependsOn` on a sibling that ended with no row; the `CHANGELOG.md` entry does not describe such a relaunch.
- [ ] (respec 2) For the scenario "A and B name the same file, A's ticket agent reports the item too big so A gets no row", the corrected prose launches B after A finishes with no sibling ticket path for A, so B's row carries no `dependsOn` on A.
- [ ] (respec 1) For the scenario "a later ticket names a sibling in Depends on", the corrected pipeline prose adds its row with `dependsOn` set to the sibling.
- [ ] (respec 1) `commands/manage.md` Mode: `run` step 0 and every other statement in `commands/`, `pipelines/`, `agents/`, `references/` about launching ticket agents for tagged standalone or docs items state the same rule as the pipeline files (no doc still says all tagged items run in parallel), and the general "launch parallel agents together" rule names the ticket stage's same-file ordering as its exception.
- [ ] (respec 2) `agents/ticket.md` tells the agent, when the prompt names earlier sibling tickets: read the sibling ticket file rather than a branch, take the changed code's end state from its Scope and everything else from `origin/<base>`, and set `Depends on` when both change the same section. Its overlap bullet and Report back say what they say at the base.
- [ ] `pipelines/milestone.md` and `pipelines/debug.md` keep their current launch rules.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No behavior the owner sees changes other than ticket-agent launch order and same-section `dependsOn`; pre-existing tests keep their assertions and the lint and unit commands pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: the overlap-found-while-exploring action, the order across the two pipelines, the barrier rule for an item naming no file, how a ticket agent reads a branchless draft sibling, and the exception to manage.md's parallel-launch rule.
- Changed: Scope states each rule (standalone then docs in BACKLOG.md order; no-file item is a barrier; overlap means no ticket and a relaunch; sibling read from its ticket Scope; `dependsOn` added to the row); new criteria for each scenario; graph.sh confirmed to accept the `dependsOn` with no script change.
- No branch work exists yet; nothing to keep.

## Re-spec 2 - 2026-11-16

- Underspecified: the agent-detected same-pass overlap rule could never fire (the agent gets no sibling list) and its relaunch could deadlock (barrier and mutual cases, review 1).
- Changed: the rule, its relaunch, and the dangling-`dependsOn` handling are deleted; the manager alone orders launches from named files and passes only sibling tickets that got a row; Scope lists the branch prose to remove.
- Branch d343a1e stands except the prose listed in Scope's rework target: launch order, same-file, disjoint, barrier, Depends on first sentence, manage.md wording, ticket.md sibling read, and the rest of the CHANGELOG entry.

## Rework 1 - 2026-11-16 (review)

Findings: review (reports/ENG-067-review-1.md) returned NEEDS_SPEC on the agent-detected overlap rule; re-spec 2 deleted the rule. Review passed the branch at tip d343a1e otherwise.

Required fixes:
- [x] Remove from pipelines/standalone.md and pipelines/docs.md Launch order the "Overlap found while exploring" bullet and every sentence after the first in the "Depends on" bullet.
- [x] Remove from agents/ticket.md the Explore-first overlap bullet and the Report-back sentence about an unnamed sibling overlap.
- [x] Remove from the CHANGELOG Unreleased entry the clause about a ticket agent finding an unnamed sibling overlap and being relaunched.
- [x] Keep everything else on the branch; the criteria tagged (respec 2) are the end state.
