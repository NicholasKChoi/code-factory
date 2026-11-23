# ENG-150: Gate agents end their reports with a verdict block, Required fixes, and Spec gaps

- **Type**: Feature
- **Component**: agents
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 120 (prose: `references/common.md` Reports, the Report sections of eight agent files, the verdict-reading statements of `commands/manage.md` and `pipelines/standalone.md`)
- **Depends on**: none
- **On merge**: CONTEXT.md Key surfaces: replace the line "Each agent's verdict words (READY, NEEDS_SPEC, APPROVE, REQUEST CHANGES, BLOCKER, ...)" with one naming the `## Verdict` block, its rules in `references/common.md` Reports, and each gate agent's words and keys in its Report section
- **Source**: design/M4.md Contracts "Verdict block" and "Required fixes and Spec gaps"; criterion M4.2

## Context

Today a gate agent's verdict is a phrase in a prose summary (review `REQUEST CHANGES`, tech-lead
`NEEDS HUMAN REVIEW - no PRs opened`, implementer `Status for the manager: ...`), which no script can
read; the M4 driver (`scripts/run-pass.py`, through `scripts/verdict.py`) needs a fixed block at the
end of every gate report, and needs Rework fixes and spec gaps in sections it can copy. This ticket
changes only the report format and the manager prose that reads it: the manager still routes every
return in a session pass, so the gate table's transitions stay as they are, and the change lands
safely before the driver exists.

## Scope

Every name below comes from design/M4.md Contracts; use them exactly.

1. **`references/common.md` Reports**: state the block's rules once, for the agents that write it
   (spec-gate, ticket, implementer, docs, review, acceptance-test, suite, tech-lead; no other agent):
   - the report ends with `## Verdict`, then `verdict: <WORD>`, then `<key>: <value>` lines, as its
     last lines;
   - each key at most once, except the repeatable `pr:` and `fail:`; no value holds a newline;
   - a report with no block, two blocks, or a word outside its agent's set is unparsed, and the
     manager treats it like a missing report (rerun once, manage.md Rules);
   - `## Required fixes`: written by a REQUEST_CHANGES review, an IMPL_DEFECT acceptance-test, and a
     suite FAIL with any `stale-test` or `impl-defect` task, just above `## Verdict`; it holds only
     `- [ ] <file:line> - <fix>` items, one per line; the suite groups each task's items under a
     `### <task id>` heading; an item that changes a criterion states the criterion's corrected end
     state inside the item as `criterion: <new text>`;
   - `## Spec gaps`: written by spec-gate, review, and tech-lead on NEEDS_SPEC and by acceptance-test
     on SPEC_GAP, just above `## Verdict`; one `- <gap>` per line, each ending in `[owner]`,
     `[mechanical]`, or no tag, with spec-gate's meanings of `owner` and `mechanical`.
   The same section's paragraph on returning a short summary says the manager reads the full report
   only when it needs more; that becomes untrue (routing reads the block) and is corrected.
2. **Each agent's Report section** (`agents/spec-gate.md` Report back, `agents/ticket.md` Report
   back, `agents/implementer.md` Report back, `agents/docs.md` Report back, `agents/review.md`
   Verdicts and Report back, `agents/acceptance-test.md` Report back plus its no-harness stop at
   the top, `agents/suite.md` Report back, `agents/tech-lead.md` Blockers found, the stack-check
   and non-fast-forward stops, the empty-stack stop in Load, and Report back) names its own words
   and keys from the design table, and when each key is written:
   - spec-gate: `READY`, `NEEDS_SPEC`; `gaps: <n> owner=<k> mechanical=<m>` on NEEDS_SPEC. Its
     Gaps list becomes `## Spec gaps`, and its `owner`/`mechanical` marks become the `[owner]` /
     `[mechanical]` tags with the same meanings.
   - ticket: `WRITTEN` (new ticket or re-spec), `NEEDS_DESIGN` (a split proposal, a standalone
     ticket over ~400 lines or needing a design decision); `ticket: <path>`, `risk:`, `questions:
     <n>` when a ticket was written. `## Proposed docs item` stays above the block.
   - implementer and docs: `needs_review`, `bounced`, `needs_spec`, `blocked` replace the `Status for
     the manager` line; `tip: <sha>` whenever the branch has a commit; `reason: <text>` on every
     word but `needs_review`.
   - review: `APPROVE`, `REQUEST_CHANGES`, `NEEDS_SPEC`, `BLOCKER`; `tip: <sha reviewed>`;
     `text-only: yes|no` on REQUEST_CHANGES (`yes` when every blocking finding is `(text)`). Each
     blocking finding gets a Required-fixes item; a `(text)` finding's item carries its exact
     replacement text. The Blocking findings list keeps its current fields.
   - acceptance-test: `PASS`, `IMPL_DEFECT`, `SPEC_GAP`, `BLOCKER`, `SKIPPED` (no harness
     configured); `tip: <sha>` when it committed tests. Any failure classified spec-gap makes the
     word SPEC_GAP (the Re-spec route already sends such a task to `needs_spec`); failures all
     impl-defect make it IMPL_DEFECT. The per-failure list keeps its classifications.
   - suite: `PASS`, `FAIL`, `BLOCKER`; `sha: <sha>` when it ran; on FAIL one
     `fail: <task id> <stale-test|impl-defect|spec-gap|environmental>` per failing task;
     `environment: ok|mismatch` on every word.
   - tech-lead: `OPENED`, `NEEDS_HUMAN_REVIEW` (blockers, blockers plus hotspots, a failed scratch,
     a non-fast-forward stop, a failed `pr.sh create`), `NEEDS_SPEC` (untested hotspots only, each
     a `## Spec gaps` line), `NOT_LINEAR` (the stack check fails), `EMPTY` (no commits ahead of the
     bottom base); one `pr: <task id> <number> <head sha> new|update` per PR the run pushed,
     bottom-up, on any word (a pushed new branch with no PR yet has no `pr:` line).
   Each agent's frontmatter `description` that names a verdict word names it in the new form (for
   example `agents/review.md`).
3. **Renamed words, every statement**: `REQUEST CHANGES` becomes `REQUEST_CHANGES` and
   `NEEDS HUMAN REVIEW` becomes `NEEDS_HUMAN_REVIEW`. Sites the search found at the base:
   `agents/review.md` (description, Contract section, Bar, Verdicts), `agents/tech-lead.md` (Load
   step 3, the non-blocking-note paragraph, Blockers found, step 3 non-fast-forward stop),
   `commands/manage.md` (Run log example line, Gate order table, Mode `drive` Human-stop). The rule
   is every statement in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and
   `README.md`; `docs/` and `README.md` held none.
4. **Gap tags, every statement**: each statement that names a spec-gate gap mark names the tag form.
   Sites at the base: `agents/ticket.md` Re-spec mode step 2, `commands/manage.md` Owner answers
   (Affects one ticket), Re-spec route, and the Risk and model choice table's ticket row.
5. **Manager reads the block** (`commands/manage.md`):
   - Files: the paragraph saying agents return a short summary and the manager opens a report only
     when routing needs more; routing now reads the report's `## Verdict` block.
   - Gate order table, Re-spec route, Batch gate steps 3 and 4 (suite and tech-lead routes,
     including "Not a linear stack" and the empty stack), Mode `drive` Human-stop, and Owner
     answers (`next.sh gaps` passes the spec-gate report's `## Spec gaps`): each route names the
     verdict word or key it reads (for example the suite's `fail:` classifications, the tech-lead
     `pr:` lines for recorded heads, review's `text-only:` for a text-only rework).
   - Rework in place step 1: the Required-fixes checklist is the report's `## Required fixes`
     items, copied verbatim (for a suite FAIL, the task's `### <task id>` group), and the Scope and
     Acceptance update takes each changed criterion from the items' `criterion:` lines. Findings,
     passed tips, `(rework N)` tags, and the lint step stay as they are.
   - Rules: "whose summary has no verdict" becomes a report with no valid verdict block (the
     common.md unparsed cases), rerun once as today.
6. **`pipelines/standalone.md`** ticket stage: "When the ticket agent reports the item as over ~400
   lines or needing a design" and the Sibling paths bullet read the ticket agent's `NEEDS_DESIGN`.
7. **`CHANGELOG.md`** `## Unreleased`: one entry.
8. **Tests**: no test is added for wording in an agent, command, or pipeline file (CLAUDE.md). The
   search of the acceptance and bot tests found no test that reads an agent report's verdict text;
   `tests/acceptance/test_graph.py` builds ticket Rework sections with `### Required fixes`, a ticket
   format this ticket leaves unchanged, so existing tests are unaffected.

**Out of scope:** `scripts/verdict.py` and its fixtures (the verdict-parser ticket), the driver and
its driver-written Rework (`scripts/run-pass.py`), manage.md's Driver handoff and the note on
driver-written Rework sections, `docs/guide.md` (it states no report format; the guide ticket
covers the driver), agents outside the eight (simplify, rebase, babysitter, debugger, designer,
planner, discovery, retro), and any change to gate transitions or the ticket's Rework section format.

## Diagrams

```mermaid
flowchart LR
  G[gate agents: spec-gate, ticket, implementer, docs, review, acceptance-test, suite, tech-lead]
  R[("report: reports/id-agent-n.md")]
  M[manager: commands/manage.md]
  T[(ticket: ## Rework N)]
  V[scripts/verdict.py, later ticket]
  G -- "writes Required fixes / Spec gaps, then ## Verdict last" --> R
  R -- "verdict: word and keys route the gate table" --> M
  R -. "parsed later" .-> V
  M -- "copies Required fixes verbatim, applies criterion: lines" --> T
```

The gate table's transitions are unchanged; only where the manager reads the verdict moves.

## Acceptance criteria

- [ ] `references/common.md` Reports states the block rules once: last lines, `## Verdict` heading,
  `verdict:` first, keys at most once except `pr:` and `fail:`, single-line values, the three
  unparsed cases and that unparsed is handled like a missing report, and the Required fixes and Spec
  gaps rules (who writes each, placement above the block, item form, suite `### <task id>` groups,
  `criterion:` lines, the three tag forms). No agent restates these rules differently.
- [ ] Each of the eight agents' Report section lists exactly its word set and keys from design/M4.md
  Contracts "Verdict block", with when each key is written, and no other agent's Report section asks
  for the block.
- [ ] Scenario: a review whose every blocking finding is `(text)` ends with `verdict: REQUEST_CHANGES`,
  `text-only: yes`, and a Required-fixes item per finding carrying the replacement text; manage.md
  routes it as a text-only rework from that key.
- [ ] Scenario: an acceptance-test run with one impl-defect and one spec-gap failure ends with
  `verdict: SPEC_GAP` and a `## Spec gaps` section; manage.md sends the task to `needs_spec`, as the
  Re-spec route does today.
- [ ] Scenario: a suite FAIL with a stale-test in one task and an environmental failure in another
  writes one `fail:` line per task and Required-fixes items only under the stale-test task's
  `### <task id>` heading; manage.md's Rework for that task copies only that group.
- [ ] Scenario: tech-lead stopped by a non-fast-forward rejection after pushing one update PR ends
  with `verdict: NEEDS_HUMAN_REVIEW` and one `pr:` line for that PR; manage.md records that head
  from the `pr:` line.
- [ ] Scenario: a standalone ticket the ticket agent finds over ~400 lines ends with
  `verdict: NEEDS_DESIGN`; `pipelines/standalone.md` adds no row for it.
- [ ] manage.md Rework in place step 1 builds the Required-fixes checklist from the report's items
  verbatim and takes changed criteria from their `criterion:` lines; `graph.sh set ... rework` still
  accepts the section (its unticked-item rule is met by the copied `- [ ]` items).
- [ ] No file under `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, or `README.md` names
  a verdict as `REQUEST CHANGES` or `NEEDS HUMAN REVIEW`, or a spec-gate gap mark in the untagged
  form, and every statement of the missing-report rule includes the unparsed cases.
- [ ] Untested hotspots: the one machine decision over the block (accept or reject a report, the
  word set per agent) is made in `scripts/verdict.py` and tested on fixtures in the verdict-parser
  ticket; this ticket adds no script, no runnable decision, and no test of prompt wording (CLAUDE.md).
  The implementer's report lists each statement changed in item 3, 4, and 5 of Scope with its file
  and section, so review checks the "Rules agree across agents" search against that list.
- [ ] Existing tests pass unchanged (`commands.unit`, `commands.acceptance`).
- [ ] `CHANGELOG.md` `## Unreleased` has an entry describing the block and sections.
- [ ] No INVARIANTS.md regressions: no step adds a PR open, un-draft, or merge path; plugin files are
  referenced only as `${CLAUDE_PLUGIN_ROOT}/...`.

## Open questions

none
