# ENG-067 review 2

Branch eng-067-standalone-ticket-stage-same-file-serial, tip 29499af, base origin/main 17d7a1f. Type Chore (prose only). This was a full review against the respec 2 criteria, not a delta review. I also reread the rework delta d343a1e..29499af line by line.

**Verdict: APPROVE**

## Blocking findings

None.

## Spec gaps

None. Re-spec 2 removed the agent-detected overlap rule and its relaunch, which closes both review-1 gaps. The manager now decides launch order alone, from the files each item names, so the agent needs no sibling list. With no relaunch, no wait cycle is left: every wait points at an item earlier in the fixed order.

## Acceptance criteria

1. (respec 1) Same file section: the second agent launches after the first and gets its ticket path. **pass**. Evidence: standalone.md:30-32 and docs.md:31-33 ("launches only after that item's ticket agent has finished, and its launch prompt names the ticket path(s) already written for that file"). The implementer report quotes base 17d7a1f standalone.md:21 ("for every tagged item, in parallel") and the changed prose. Review 1 confirmed the docs.md base quote ("with the standalone items, in parallel").
2. Different files still launch in parallel. **pass**. Evidence: standalone.md:33-34 and docs.md:34-35.
3. (respec 1) Standalone first, then docs, each group in BACKLOG.md order, stated the same way in both files. **pass**. The Launch order blocks in the two files are byte-identical (standalone.md:27-42, docs.md:28-43).
4. (respec 1) A, B (no file), C: B launches after A, and C launches after B. **pass**. Evidence: standalone.md:35-36 and docs.md:36-37 (B is a barrier both ways).
5. (respec 2) The manager alone decides; nothing tells an agent to detect or report a same-pass overlap, to relaunch for one, or to handle a dangling `dependsOn`; the CHANGELOG describes no relaunch. **pass**.
   - A grep of commands/, pipelines/, agents/, references/, docs/guide.md and README.md for relaunch, same pass and sibling finds none.
   - The remaining "relaunch" hits are unrelated: manage.md:465, :637, :670 (lint format fix), :696, :1294, and milestone.md:101 and :115.
   - The d343a1e..HEAD delta deletes exactly the Overlap bullet, the Depends-on tail, ticket.md's Explore-first bullet and Report-back sentence, and the CHANGELOG clause.
6. (respec 2) A and B name the same file and A is too big: B launches after A with no path for A, so B's row has no `dependsOn` on A. **pass**.
   - standalone.md:38-40 and docs.md:39-41 (Sibling paths) say only siblings that got a row are passed.
   - B still waits for A to finish (Same file rule).
   - The too-big path deletes A's ticket file and adds no row (standalone.md:44-45).
7. (respec 1) A later ticket that names a sibling in Depends on gets a row with `dependsOn`. **pass**.
   - standalone.md:24, :41-42 and docs.md:25, :42-43 cover it.
   - scripts/graph.sh `add` takes arbitrary `col=value` cells, and `dependsOn` is a known column (graph.sh:93-96).
8. (respec 1) manage.md step 0, every other statement, and the parallel-launch exception agree. **pass**.
   - manage.md:785-786 defers to the two pipeline files.
   - manage.md:165-166 names the ticket stage as the exception.
   - No doc in agents/, commands/, pipelines/, references/, docs/guide.md or README.md still says tagged-item ticket agents all launch in parallel. milestone.md:124 is the outline-wave rule, which is out of scope.
9. (respec 2) ticket.md: read the sibling ticket file rather than a branch, take the end state from its Scope and the rest from `origin/<base>`, and set Depends on for the same section. The overlap bullet and Report back match the base. **pass**.
   - ticket.md:19-23 and :87 carry the new rule.
   - The overlap bullet (ticket.md:70-72) and Report back (ticket.md:204-208) are identical to 17d7a1f. The diff on agents/ticket.md touches only Explore first and the Write bullet.
10. milestone.md and debug.md unchanged. **pass**. Neither is in the diff.
11. CHANGELOG `## Unreleased` has an entry. **pass**.
   - Per the LESSONS rule, I reread the whole entry against the whole branch diff. Each clause is true: standalone then docs in BACKLOG.md order, same-file items one after another with the earlier path, the no-file item waiting on everything ahead, `dependsOn` on a named sibling, and the four files.
   - It no longer mentions a relaunch.
   - It leaves out that the no-file item also blocks the items behind it, which is an omission and not a false claim.
12. Chore: no owner-visible change beyond launch order and same-section `dependsOn`, no pre-existing test assertion changed, lint and unit pass. **pass**.
   - No test files are in the diff.
   - `commands.lint` exit 0; shellcheck was present and ran.
   - `commands.unit`: 74 tests OK, 21 skipped (discord.py is absent locally).
13. No INVARIANTS.md regressions. **pass**. See below.

## Invariants touched

- **Rules agree across agents: holds.**
  - The two pipeline blocks are identical.
  - manage.md defers to them at both sites.
  - ticket.md's sibling read matches what the pipelines pass: ticket paths of siblings that have a row.
  - The pipelines no longer expect a report that ticket.md does not produce.
- **Merging stays gated: holds.** No gh pr calls were added.
- **Plugin paths stay portable: holds.** manage.md:166 names the pipeline files as cross-references, not as paths to run. manage.md:782-784 keeps `${CLAUDE_PLUGIN_ROOT}`.

## Checklist

- spec-checklist:
  - The Key surfaces are unchanged. `dependsOn` is the existing TASK-GRAPH column.
  - Nothing out of scope was implemented: milestone.md, debug.md, gate parallelism and scripts are untouched.
  - No invented constants.
- REPO.md Every diff: no REPO.md field or state format change, so no migration is needed. CHANGELOG has an entry. Rule consistency was grepped (criteria 5 and 8).
- Engine prompts:
  - Each step traces to the manager (pipeline ticket stage) or the ticket agent.
  - Every input exists. The sibling ticket path comes from `$PROJECT_DIR/tickets/`, which the earlier agent wrote. The files an item names come from its BACKLOG.md bullet.
  - Nothing needs a dialog or a write outside the repo.
- Chore: confirmed under criterion 12.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- The "Sibling paths" parenthetical in docs.md:39-40 names "reported too big or needing a design". A docs sibling that loses its row does so because it "needs a decision no code states" (docs.md:45-47). The rule itself ("names only sibling tickets that got a row") covers that case, and the parenthetical is only an example.
- The Scope's "manager alone decides; an agent never detects or relaunches" is held by absence and by "decide it from the files each item names". It is not a separate sentence, and criterion 5 asks only for the absence.
- ticket.md:23-24: "Task branches stay off origin ... so the tip lives in the task checkout" now follows the sibling sentence that says a sibling has no tip, so "the tip" reads less directly. Carried over from tip d343a1e and harmless.
- manage.md:166 is wider than the surrounding wrap (about 120 columns). This is cosmetic.

## Coverage

- Reviewed the full diff origin/main...29499af (CHANGELOG.md, agents/ticket.md, commands/manage.md, pipelines/docs.md, pipelines/standalone.md) and the delta d343a1e..29499af.
- Also read the ticket, implementer report 2, review 1, the docs.md and standalone.md too-big and delivery paragraphs, ticket.md Explore first and Report back, and graph.sh `add`.
- No UI, and `commands.preview` is empty, so no inspection ran. LSP was not used because the change is prose.
- Followed the REPO.md Review checklist sections Every diff and Engine prompts.
