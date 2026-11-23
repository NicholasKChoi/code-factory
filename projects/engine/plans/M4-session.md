# M4 interactive session plan

Handoff file for the interactive build of M4 (scripted manager for `run` mode). Every fresh context
starts by reading this file, then the `Resume` section's pointers. Update `Resume` and the phase
checkboxes before each context clear.

## Why a hybrid

Cost data (`scripts/drive-cost.py`, 2026-11-16..22): $419 over 129 passes, $3.67 per ticket. Manager
23.6%, implementer 21.2%, review 17.3%, ticket 14.7%, tech-lead 8.7%, spec-gate 5.7%. High-risk
tickets average 2.4 NEEDS_SPEC bounces. The core of M4 is one tightly coupled, high-risk state
machine with a design that will change while it is built, which is the factory's most expensive case.
The session does the parts that bounce (criteria, design, tickets, core implementation). The factory
runs the cheap independent gates (spec-gate, review, acceptance-test, tech-lead) and builds the
periphery.

## Ground rules

- **The session acts as an interactive manager.** It writes state the way the milestone pipeline
  would, so the factory can pick up at any stage: `MILESTONES.md` section, `design/M4.md`,
  `plans/M4.md`, tickets, graph rows, and `checkpoint.json` `milestone` `{id, step, waiting}`
  updated and committed on every stage change (pipelines/milestone.md).
- **Lock.** Take the manager lock (`lock.sh acquire <PROJECT_DIR> milestone --wait`) only while
  writing state, and release it when a phase ends, so drive loops can run between phases. Never
  write the state dir while a drive loop holds the lock.
- **Owner questions are asked in chat, not on the board**, and the answers are written into the
  design or ticket at once.
- **Every ticket must be valid for the factory**, built or not:
  - It follows `templates/ticket.md`: Type Feature (Chore only when no visible behavior changes),
    Milestone `M4`, Component from PROJECT.md, and Risk per `strongModelTriggers` / REPO.md
    `criticalPaths`.
  - `ticket-lint.py --graph TASK-GRAPH.md --spec <code repo> origin/main <ticket>` reports no
    errors. Run it as one plugin-script call per Bash call.
  - Its row is added with `graph.sh add` (status `draft`, criteria, risk, component, dependsOn),
    and the milestone's `covered by` column is filled in.
  - A `code-factory:spec-gate` agent returns READY before the ticket is built. It runs on sonnet
    and costs about $0.13 per run. This is the independent check that the ticket is buildable
    without guessing.
- **Session-built tickets still go through the factory's review gates.** For each one, the
  session:
  - checks out with `checkout.sh task`,
  - implements it with acceptance cases in `tests/acceptance/`,
  - runs `bash -n`, `shellcheck -S warning`, and the unittest suite, then a run in a scratch repo
    under `$TMPDIR`,
  - commits on the task branch and writes `reports/<id>-implementer-1.md` (the file `review.md`
    reads),
  - sets the row to `needs_review` with `branchTip`, and releases the lock.

  The factory then runs review, acceptance-test, tech-lead and the PR. Rework comes back to the
  session, not to an implementer agent: the session holds those rows at `rework` until it picks
  them up.
- **Merging is inert until switched on.** The scripted pass is used only when a new REPO.md field
  opts in, so merging it does not change what running drive loops execute. A new field needs a
  migration and a `stateVersion` bump (CLAUDE.md).
- **CLAUDE.md applies to every commit**:
  - stage with `git add -u` or explicit paths,
  - add a CHANGELOG `## Unreleased` entry,
  - write no tests that assert prompt wording,
  - update every reader when a REPO.md field changes.

## Context clears

Clear the context at each `CLEAR` marker below, and also whenever the context passes about 150k
tokens partway through a phase. Before clearing:
1. Commit the state (`code-factory: M4 <what>`) and push.
2. Update `Resume` below with the phase, the next action, and any open decision.
3. Tell the owner: "clear now; resume with: read
   `.claude/code-factory/projects/engine/plans/M4-session.md`".

## Phases

### Phase 1: criteria and design (one context)

- [x] Read the design inputs:
  - `commands/manage.md`: Files, Graph, Gate order, Checkouts, Rework in place, Re-spec route,
    Cap, Risk and model choice, Lean, Mode `run`, Mode `drive`, Batch gate, Auto-merge, Rebases.
  - `scripts/drive-loop.sh`, `scripts/next.sh` and `scripts/pass-context.sh`.
  - The return contract (verdict line, report path) of each gate agent: ticket, spec-gate,
    implementer, review, acceptance-test, suite, tech-lead, simplify, rebase, babysitter.
  - `design/M3.md`, for its form.
- [x] Stage 0: write the `## M4` section of `MILESTONES.md`, taking only the M4 backlog item. Draft
  the exit criteria, the owner confirms them in chat, and the item comes out of `BACKLOG.md`. Draft
  criteria:
  - M4.1: a script runs one `run` pass: reconcile, gate order, parallel `claude -p --agent` launches
    with model per risk, verdict parsing, and graph transitions. No manager model session runs.
  - M4.2: the gate that finds defects writes the ticket's Rework (or Re-spec) section, not the
    manager.
  - M4.3: model calls stay only for owner-answer routing and the summary headline, on haiku or
    sonnet with short prompts.
  - M4.4: `drive-loop.sh` uses the script for `run` picks when the REPO.md opt-in is set. Other
    picks still use a manage session.
  - M4.5 (evidence): `drive-cost.py` over at least N real passes shows manager cost per pass down
    at least 70% against the M3.6 baseline, with reworks and escapes not up.
- [x] Stage 1: the session writes `design/M4.md` itself, with no designer agent. It covers:
  - the module and seam, the state machine, the verdict grammar for each agent, and the
    agent-prompt contract changes for M4.2,
  - the REPO.md opt-in field and its migration,
  - the failure modes: unparsable verdict, agent crash, context cap, lock yield,
  - the extension points for M5.

  The owner approves it in chat. Set `checkpoint.json` `milestone` to step `2 plan`.
- [x] Commit and release the lock. **CLEAR 1.**

### Phase 2: plan and tickets (one context)

- [x] Write `plans/M4.md`: dependency-ordered outlines, each tagged `[session]` or `[factory]`.
  Expected split:
  - `[session]`: the pass-driver script and verdict parser, graph transitions and parallel
    launches, and the drive-loop integration.
  - `[factory]`: agent-prompt changes for gate-written Rework sections, the `manage.md` rewiring and
    fallbacks, the REPO.md field with its migration and readers, docs (`docs/guide.md`), and
    CHANGELOG.
- [x] Write the tickets as ENG-150 and up in dependency order. Check each with ticket-lint, add its
  graph row, and fill in `covered by`.
- [x] Resolve open questions in chat (stage 4). Delete `checkpoint.json` `milestone` once stage 4
  is done.
- [ ] Launch `code-factory:spec-gate` on every ticket in parallel. Fix NEEDS_SPEC gaps in the
  session and re-gate until READY.
- [ ] Commit, push and release the lock. **CLEAR 2.**
- [ ] The factory can now run the `[factory]` tickets in drive loops, in parallel with Phase 3.
  Session-built rows stay `ready` but are marked in-progress by the session (`in_progress`) so the
  factory does not launch an implementer on them.

### Phase 3: build the core (one context per ticket)

For each `[session]` ticket, in dependency order:
- [ ] Take the lock and run `checkout.sh task`. Set the row to `in_progress` and release the lock.
- [ ] Implement it with acceptance cases. Check it (`bash -n`, shellcheck, unittest) and run it in a
  scratch repo.
- [ ] Write the implementer report. Take the lock, set `needs_review` and `branchTip`, commit,
  release the lock.
- [ ] Run `/code-review` locally first if the diff is large. The factory then runs its gates and
  opens the PR.
- [ ] **CLEAR** after each ticket.

### Phase 4: switch on and measure

- [ ] When every M4 PR is merged and no loop is running, set the opt-in on this repo's REPO.md.
- [ ] Let drive loops run real work: standalone backlog items, issue tickets.
- [ ] After at least N passes, run `drive-cost.py --since <switch date>` and compare it with the
  M3.6 baseline. Record the evidence against M4.5.
- [ ] Decide about M5 (the other modes) from the measured savings. Run the retro.

## Resume

- Phase: 2, spec-gate round 1 done; re-spec round next. Tickets ENG-150..156 are in the graph.
  ENG-151 is `ready` (READY at reports/ENG-151-spec-gate-2.md), but decision (g) extends it, so it
  needs a re-spec and a re-gate too. Lock: held by the old session; a new one takes it with
  `lock.sh acquire <PROJECT_DIR> milestone --wait`.
- Decisions from round 1: design/M4.md Owner decisions (g)-(j) (2026-11-23). Done already in the
  tickets: the handoff line grammar `h<k> <id> <kind> <agent|-> <report|-> <word|-> <why>` with
  kinds return/error/state/ci/auto-merge (ENG-152 Scope 13; ENG-153 uses it); ENG-156 re-spec 2.
- Next action: re-spec each ticket against its latest spec-gate report plus the decisions, lint,
  set `needs_spec`, then re-gate in parallel:
  - ENG-151 (session): add (g) cross-field checks and the allow rule `Bash(python3 $scripts/verdict.py *)`
    (allow.sh, commands/upgrade.md, init.md lists); add the `criterion: <n>:` form to Fix parsing (h).
  - ENG-152 (session): reports/ENG-152-spec-gate-1.md gaps 1-11 (decision (j) settles gap 7: record a
    PROJECT.md Decisions line); plus (h): the Rework writer edits criterion n in place.
  - ENG-153 (session): reports/ENG-153-spec-gate-1.md gaps 1-9; (i) settles gap 1 (one-row batches),
    which also settles 2 (test the models override); wait on each opened PR's CI.
  - ENG-150 (factory, ticket agent on opus): reports/ENG-150-spec-gate-2.md gaps 2-5; (g) settles
    gap 1 (agents run verdict.py; depends on ENG-151); (h) sets the `criterion: <n>:` form.
  - ENG-154 (factory, ticket agent on opus): reports/ENG-154-spec-gate-2.md gaps 1-7; migration 011
    becomes a tested `.sh`; with (g) the verdict.py allow rule is ENG-151's, so drop it here.
  - ENG-155 (factory, ticket agent on opus): reports/ENG-155-spec-gate-2.md; its gap 1 is settled by
    ENG-152 Scope 13's grammar (key `h<k>` for `done`, routing per kind); (h) removes the
    criterion-reading prose hotspot (readers unchanged); keep `driver-handoff.py list/done` tested,
    with an idempotent rerun test.
  - ENG-156: reports/ENG-156-spec-gate-3.md gap settled in re-spec 2; re-gate only.
  - Update the design body (Contracts, stage 4) to match (g)-(i), and graph dependsOn ENG-150 += ENG-151.
- Then: set READY rows ready, mark the session rows (151-153) `in_progress`, commit, push, release the
  lock, CLEAR 2.
- Open decisions: none.
