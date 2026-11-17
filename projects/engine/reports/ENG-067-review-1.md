# ENG-067 review 1

Branch eng-067-standalone-ticket-stage-same-file-serial, tip d343a1e, base origin/main 17d7a1f. Type Chore (prose only). Full review, not delta.

**Verdict: NEEDS_SPEC**

The prose does what the Scope asks. The Scope's "overlap found while exploring" rule has two gaps the implementer cannot close without a spec decision: the agent is never given the list of sibling items, and the rule can deadlock.

## Spec gaps (NEEDS_SPEC)

1. pipelines/standalone.md:38-40, pipelines/docs.md:39-41, agents/ticket.md:73-75 - contract - **the ticket agent has no input that lists the other items in the pass.** ticket.md tells the agent to report "a sibling item of the same pass that your prompt did not name". But the launch rule (standalone.md:21-25, docs.md:22-26) passes only the item itself, its Type, Milestone and Priority. Nothing tells the agent to read the tagged items in `$FACTORY_DIR/BACKLOG.md`. A sibling still in flight has no ticket file in `$PROJECT_DIR/tickets/`. So the agent can find an overlap only with a sibling that already has a ticket, which is the one case the prompt already names. As written the rule cannot be reached, which is the Engine prompts checklist case "a step that uses an input its launch does not provide". The spec must decide how the agent learns of its siblings. Either the launch prompt lists the other tagged items of the pass (id or title and named files), or ticket.md says to read the tagged items in BACKLOG.md. Decider: ticket author on re-spec. No owner decision is needed.

2. pipelines/standalone.md:36-40, pipelines/docs.md:37-41 - correctness - **"relaunch it after the sibling's agent has finished" plus "It stays in flight until the relaunch finishes" can deadlock or loop.** Two concrete cases:
   - Barrier case: A names no file (a barrier), and B is behind it. A's agent finds an overlap with B. A stays in flight until its relaunch, and that relaunch waits for B's agent to finish. B waits for A because of the barrier. Neither ever launches.
   - Mutual case: A and C name disjoint files and run in parallel, and each reports an overlap with the other. Each relaunch waits for the other's agent, and each counts as in flight until its own relaunch finishes. Nothing says which one goes first, and "passing the sibling's ticket path" refers to a ticket neither agent wrote.

   The spec must give a tie-break. Suggested rule: when the reported sibling is behind the reporting item in launch order, or has also reported an overlap, the item ahead runs first. Relaunch it with no sibling path, and add the sibling to the items that wait for it (relaunched with the ticket path the first one writes). Only an item that is behind its sibling waits for that sibling. Decider: ticket author on re-spec.

## Blocking findings

None beyond the spec gaps above. The implementer followed the Scope as written.

## Acceptance criteria

1. (respec 1) Same file section: the second agent waits and gets the first ticket's path. **pass** (standalone.md:31-33, docs.md:32-34). The implementer report quotes the base prose at 17d7a1f ("for every tagged item, in parallel" / "with the standalone items, in parallel") and the changed prose. The base prose does not discriminate the two cases; the changed prose does.
2. Different files run in parallel. **pass** (standalone.md:34-35, docs.md:35-36).
3. (respec 1) Standalone items first, then docs, each in BACKLOG.md order, stated the same in both files. **pass** (standalone.md:30 and docs.md:31 are identical).
4. (respec 1) A, B (no file), C: B waits for A and C waits for B. **pass** (standalone.md:36-37, docs.md:37-38).
5. (respec 1) Overlap found while exploring: no ticket, no row, relaunch with the sibling's path. **pass as worded**, but see spec gaps 1 and 2: the agent cannot detect the case, and the relaunch can deadlock.
6. (respec 1) A later ticket that names a sibling in Depends on gets a row with `dependsOn`. **pass** (standalone.md:24 and :41-42, docs.md:25 and :42-43).
7. (respec 1) manage.md step 0, other statements, and the parallel-launch exception agree. **pass**. manage.md:785-786 points to the pipeline files, and manage.md:165-166 names the exception. A grep of commands/, pipelines/, agents/, references/ and docs/guide.md finds no other statement that tagged-item ticket agents run in parallel. init.md:202, discovery.md:29, manage.md:365 and :763 (gates) are unrelated.
8. (respec 1) agents/ticket.md handles siblings: read the ticket file, take the end state from its Scope and the rest from `origin/<base>`, set Depends on, and report an unnamed overlap. **pass** (ticket.md:19-23, :73-75, :90, Report back). The unnamed-overlap clause has no input to act on (spec gap 1).
9. milestone.md and debug.md unchanged. **pass** (not in the diff).
10. CHANGELOG entry. **pass**. I reread the entry against the whole diff and it is accurate. It leaves out that a no-file item also blocks the items behind it; that omission is not false.
11. No owner-visible change beyond launch order and `dependsOn`, pre-existing tests unchanged, lint and unit pass. **pass**. No test files changed. `commands.lint` exited 0. `commands.unit`: 74 tests OK, 21 skipped (discord.py is absent locally).
12. No INVARIANTS.md regressions. **pass**, see below.

## Invariants touched

- Rules agree across agents (agents/**, commands/**, pipelines/**): **holds**. Both pipeline files carry the identical Launch order block. manage.md defers to them. ticket.md's report form ("report the sibling and no ticket file") matches what the pipelines act on ("it writes no ticket; add no row").
- Merging stays gated: **holds**. No gh pr calls were added.
- Plugin paths stay portable: **holds**. manage.md:166 names `pipelines/standalone.md` and `pipelines/docs.md` as cross-references, not as paths to execute or read. manage.md:972 already uses `references/common.md` the same way.

## Checklist

- spec-checklist: Key surfaces unchanged. Nothing out of scope is implemented (milestone.md, debug.md, gate parallelism and scripts are untouched). No invented constants. Engine invariants are covered above.
- REPO.md Every diff: no REPO.md field or state format change, so no migration is needed. No `${CLAUDE_PLUGIN_ROOT}` regressions. Rule consistency was grepped (see criterion 7). CHANGELOG has an entry.
- Engine prompts: each step was traced to the manager (pipeline stage) or the ticket agent. The gap found is spec gap 1. Nothing needs a dialog or a write outside the repo in a headless pass.
- Chore: no pre-existing test assertion changed. The owner-visible change is limited to what the ticket allows.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- The dangling-`dependsOn` clause (standalone.md:42-45, docs.md:43-46) was added on spec-gate 2's note. Its "relaunched for an overlap and not yet written" case is close to unreachable: a later agent is passed only ticket paths already written, so it would not name a sibling that has no ticket. This is harmless.
- ticket.md:69-71, the older overlap bullet ("report the overlap and propose merging the tickets"), sits next to the new sibling bullet. A re-spec could say the new bullet applies to same-pass siblings and the old one to open tickets from earlier passes.

## Coverage

Reviewed the full diff: CHANGELOG.md, agents/ticket.md, commands/manage.md, pipelines/docs.md, pipelines/standalone.md. I also read the ticket, the implementer report, spec-gate 2, the manage.md Backlog intake and step 0 context, and ticket.md Explore first. There is no UI and `commands.preview` is empty, so no inspection ran. LSP was not used because the change is prose. The REPO.md Review checklist sections that apply (Every diff, Engine prompts) were followed.
