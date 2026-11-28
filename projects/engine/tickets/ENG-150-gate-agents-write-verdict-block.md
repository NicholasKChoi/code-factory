# ENG-150: Gate agents end their reports with a verdict block, Required fixes, and Spec gaps

- **Type**: Feature
- **Component**: agents
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: Claude Code honors the `Bash(python3 <scripts>/verdict.py *)` allow rule (ENG-151) in a headless drive pass, so the agents' and the manager's self-check calls are not denied; tests can only model this. If it is denied or exits 2, the agent returns naming the failure (Scope 1 Self-check) and the manager treats the report per manage.md Rules
- **LOC estimate**: 150 (prose: `references/common.md` Reports, the Report sections of eight agent files, the verdict-reading statements of `commands/manage.md` and `pipelines/standalone.md`)
- **Depends on**: ENG-151
- **On merge**: CONTEXT.md Key surfaces: replace the line "Each agent's verdict words (READY, NEEDS_SPEC, APPROVE, REQUEST CHANGES, BLOCKER, ...)" with one naming the `## Verdict` block, its rules in `references/common.md` Reports, the `scripts/verdict.py` self-check, and each gate agent's words and keys in its Report section
- **Source**: design/M4.md Contracts "Verdict block" and "Required fixes and Spec gaps", Owner decisions (g) and (h); criterion M4.2

## Context

Today a gate agent's verdict is a phrase in a prose summary (review `REQUEST CHANGES`, tech-lead
`NEEDS HUMAN REVIEW - no PRs opened`, implementer `Status for the manager: ...`), which no script can
read; the M4 driver (`scripts/run-pass.py`, through `scripts/verdict.py`) needs a fixed block at the
end of every gate report, and needs Rework fixes and spec gaps in sections it can copy. This ticket
changes the report format, has each gate agent check its own report with `scripts/verdict.py`
(ENG-151, which owns the grammar and cross-field rules and their tests), and changes the manager prose
that reads the report; the manager still routes every return, so the gate table's transitions stay as
they are.

## Scope

Every name below comes from design/M4.md Contracts and Owner decisions; use them exactly. Decisions
(g) to (j) override Contracts where they differ. `scripts/verdict.py` (new in ENG-151) is described as ENG-151 leaves
it: `verdict.py <agent> <report>` exits 0 on a parsed report that meets its agent's cross-field rules
(stdout `verdict=<WORD>`, then `<key>=<value>` lines and the `section.` counts), exits 3 with one
`verdict.py: unparsed: <reason>` stderr line naming the failed rule (grammar or cross-field), exits 2
on a wrong argument count or unknown agent, and ENG-151's `allow.sh` rule allows the call. Where a
Scope line below and the new `verdict.py` header contract disagree on a rule, the implementer
returns `needs_spec` naming both, and does not pick one. (respec 1)

1. **`references/common.md` Reports**: state the block's rules once, for the agents that write it
   (spec-gate, ticket, implementer, docs, review, acceptance-test, suite, tech-lead; no other agent):
   - the report ends with `## Verdict`, then `verdict: <WORD>`, then `<key>: <value>` lines, as its
     last lines;
   - each key at most once, except the repeatable `pr:` and `fail:`; no value holds a newline;
   - a report with no block, two blocks, or a word outside its agent's set, or one that fails its
     agent's cross-field rules, is unparsed; for these eight agents the manager treats an unparsed
     report like a missing report (rerun once, manage.md Rules). Other agents write no block and only
     the missing-output rule applies to them. (respec 1)
   - `## Required fixes`: written by a REQUEST_CHANGES review, an IMPL_DEFECT acceptance-test, and a
     suite FAIL with any `stale-test` or `impl-defect` task, as the last `##` section before `##
     Verdict`; a report holds `## Required fixes` or `## Spec gaps`, never both; it holds only
     `- [ ] <file:line> - <fix>` items, one per line; the suite groups each task's items under a
     `### <task id>` heading; an item that changes a criterion carries it as `criterion: <n>: <new
     text>` (n is the 1-based Acceptance criteria item it replaces) or `criterion: new: <text>` (a
     criterion to append). (respec 1)
   - `## Spec gaps`: written by spec-gate, review, and tech-lead on NEEDS_SPEC and by acceptance-test
     on SPEC_GAP, and on no other word, just above `## Verdict`; one `- <gap>` per line, each ending in `[owner]`,
     `[mechanical]`, or no tag, with spec-gate's meanings of `owner` and `mechanical`.
   - **Self-check** (respec 1, respec 5): before returning, the agent runs
     `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py" <agent> <report path>` alone in its own Bash
     call, in the Call shape `commands/manage.md` Plugin script calls states (`python3`, then the
     quoted script path), the only shape the allow rules match. Exit 0: return. Exit 3: fix the report for the stderr reason and run it again, until it
     exits 0. Exit 2, or any other failure of the call itself (a denied call, a missing script): do not
     loop; return, and name the failure and its message in the returned summary. The rule and the call
     are stated here once; each agent's Report section points at it with its own agent name.
   The same section's paragraph on returning a short summary says the manager reads the full report
   only when it needs more; that becomes untrue (routing reads the block) and is corrected.
2. **Each agent's Report section** (`agents/spec-gate.md` Report back, `agents/ticket.md` Report
   back, `agents/implementer.md` Report back, `agents/docs.md` Report back, `agents/review.md`
   Verdicts and Report back, `agents/acceptance-test.md` Report back plus its no-harness stop at
   the top, `agents/suite.md` Report back, `agents/tech-lead.md` Blockers found, the stack-check
   and non-fast-forward stops, the empty-stack stop in Load, and Report back) names its own words
   and keys from the design table, when each key is written, and the common.md self-check with its
   agent name:
   - spec-gate: `READY`, `NEEDS_SPEC`; `gaps: <n> owner=<k> mechanical=<m>` on NEEDS_SPEC. Its
     Gaps list becomes `## Spec gaps`, and its `owner`/`mechanical` marks become the `[owner]` /
     `[mechanical]` tags with the same meanings.
   - ticket: `WRITTEN` (new ticket or re-spec), `NEEDS_DESIGN` (no ticket written: a split proposal,
     a standalone ticket over ~400 lines or needing a design decision, or an overlap with another
     ticket that `agents/ticket.md` reports instead of writing one); `ticket: <path>`, `risk:`, `questions:
     <n>` when a ticket was written. `## Proposed docs item` stays above the block.
   - implementer and docs: `needs_review`, `bounced`, `needs_spec`, `blocked` replace the `Status for
     the manager` line; `tip: <sha>` whenever the branch has a commit; `reason: <text>` on every
     word but `needs_review`.
   - review: `APPROVE`, `REQUEST_CHANGES`, `NEEDS_SPEC`, `BLOCKER`; any spec gap makes the word
     NEEDS_SPEC, and then no Required fixes are written (blocking findings stay in the report's
     Blocking findings list); `tip: <sha reviewed>` whenever a tip was reviewed (a BLOCKER that
     stopped before reviewing may omit it);
     `text-only: yes|no` on REQUEST_CHANGES (`yes` when every blocking finding is `(text)`). Each
     blocking finding gets a Required-fixes item; a `(text)` finding's item carries its exact
     replacement text and the `(text)` mark in the form the new `verdict.py` checks `text-only:` against.
     The Blocking findings list keeps its current fields; the review "Spec gaps (NEEDS_SPEC)" fields
     move into `## Spec gaps` lines unchanged. (respec 1)
   - acceptance-test: `PASS`, `IMPL_DEFECT`, `SPEC_GAP`, `BLOCKER`, `SKIPPED` (no harness
     configured); `tip: <sha>` (the branch tip after its work, tests committed or not) on `PASS`
     and `IMPL_DEFECT`, as ENG-151's cross-field rules require. Any failure classified spec-gap makes the
     word SPEC_GAP (the Re-spec route already sends such a task to `needs_spec`); failures all
     impl-defect make it IMPL_DEFECT. The per-failure list keeps its classifications.
   - suite: `PASS`, `FAIL`, `BLOCKER`; `sha: <sha>` when it ran; on FAIL one
     `fail: <task id> <stale-test|impl-defect|spec-gap|environmental>` per failing task;
     `environment: ok|mismatch` on PASS and FAIL, and on BLOCKER when known. (respec 5) A task
     whose failures fall into more than one class gets one `fail:` line (verdict.py rejects a second
     line for a task) carrying the highest class present, in the order spec-gap, impl-defect,
     stale-test, environmental, mirroring acceptance-test's "any spec-gap makes SPEC_GAP". Every
     failure keeps its own classification in the per-failure list. When the line's class is
     impl-defect or stale-test, the task's `### <task id>` group holds an item for each of its
     impl-defect and stale-test failures, and none for its environmental ones; when it is
     spec-gap, the task has no group and its re-spec findings are all of its failures in the
     per-failure list, whatever their class. `agents/suite.md` Report back (the `fail:` key and the
     Required fixes bullet) states this, and `commands/manage.md` Re-spec route's suite findings
     ("for the suite, its failure list") name that task's failures of every class.
   - tech-lead: `OPENED`, `NEEDS_HUMAN_REVIEW` (blockers, blockers plus hotspots, a failed scratch,
     a non-fast-forward stop, a failed `pr.sh create`), `NEEDS_SPEC` (untested hotspots only, each
     a `## Spec gaps` line keeping today's `task - file:lines - how it could break - test case to
     add` fields), `NOT_LINEAR` (the stack check fails), `EMPTY` (no commits ahead of the bottom
     base); one `pr: <task id> <number> <head sha> new|update` per PR the run pushed, bottom-up, on
     any word. The report text above the block keeps listing every branch the run pushed with its
     SHA and new/update (a pushed new branch with no PR yet included, which has no `pr:` line), and
     for each update whether its body was rewritten or the rewrite failed, with the saved file or
     that it was not saved and the `next.sh` exit, as step 3 and Report back state today. (respec 1)
   Each agent's frontmatter `description` that names a verdict word names it in the new form (for
   example `agents/review.md`).
3. **Renamed words, every statement**: `REQUEST CHANGES` becomes `REQUEST_CHANGES` and
   `NEEDS HUMAN REVIEW` becomes `NEEDS_HUMAN_REVIEW`. Sites the search found at the base:
   `agents/review.md` (description, Contract section, Bar, Verdicts), `agents/tech-lead.md` (Load
   step 3, the non-blocking-note paragraph, Blockers found, step 3 non-fast-forward stop),
   `commands/manage.md` (Run log example line, Gate order table, Mode `drive` Human-stop). The rule
   is every statement in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and
   `README.md`; `docs/` and `README.md` held none.
4. **Gap tags, every statement**: each statement that tells a reader to mark or read a spec-gate gap
   as `owner` / `mechanical` names the tag form `[owner]` / `[mechanical]`. Sites at the base (the
   known set): `agents/spec-gate.md` Report back (the Gaps bullet that says to mark gaps `owner` and
   `mechanical`) and Check item 6 (a standalone ticket needing a design decision "is an `owner` gap",
   which names the `[owner]` form), `agents/ticket.md` Re-spec mode step 2, `commands/manage.md` Owner answers (Affects
   one ticket), Re-spec route, and the Risk and model choice table's ticket row. Open-question marks
   (`owner` / `designer`) and other uses of the words (babysitter "Strictly mechanical", planner)
   are not gap marks and are unchanged. (respec 1)
5. **Manager reads the block** (`commands/manage.md`):
   - Files: the paragraph saying agents return a short summary and the manager opens a report only
     when routing needs more; routing now reads the report's `## Verdict` block.
   - Gate order table, Re-spec route, Batch gate steps 3 and 4 (suite and tech-lead routes,
     including "Not a linear stack" and the empty stack), Mode `drive` Human-stop, and Owner
     answers (`next.sh gaps` passes the spec-gate report's `## Spec gaps`): each route names the
     verdict word or key it reads (for example the suite's `fail:` classifications, the tech-lead
     `pr:` lines for recorded heads, review's `text-only:` for a text-only rework).
   - Batch gate step 4, tech-lead: the word and each PR's recorded head (`pr:` lines) come from the
     block; the pushed branches for Record origin's tip (a pushed new branch with no PR included)
     and each update's body state for Stale PR body come from the report text above the block, as
     today. (respec 1)
   - Rework in place step 1 (respec 1): for a review, acceptance-test, or suite bounce, the
     Required-fixes checklist is the report's `## Required fixes` items copied verbatim under the
     Rework's `### Required fixes`; for a suite FAIL only the items of that task's `### <task id>`
     group, without the group heading. Every other gate (tech-lead via an owner answer, babysit,
     owner, rebase) builds the checklist as today. Each `criterion: <n>: <text>` line replaces
     Acceptance criteria item n in place and each `criterion: new: <text>` line appends one, both
     tagged `(rework N)`. Findings, the Scope update, passed tips, the lint step, and the text-only
     and rebase kinds stay as they are.
   - Rules (respec 1, respec 5): the missing-output bullet ("whose summary has no verdict") becomes:
     for the eight block-writing agents, a report that `verdict.py <agent> <report>` rejects (exit 3)
     is handled like a missing report, rerun once as today; the manager runs that call as
     `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py" <agent> <report>`, alone in its own Bash
     call (the Call shape form), and an exit 2 or failed call goes under Needs you. Every other agent keeps the
     missing-output rule only.
6. **`pipelines/standalone.md`** ticket stage: "When the ticket agent reports the item as over ~400
   lines or needing a design" and the Sibling paths bullet read the ticket agent's `NEEDS_DESIGN`.
7. **`CHANGELOG.md`** `## Unreleased`: one entry.
8. **Tests**: no test is added for wording in an agent, command, or pipeline file (CLAUDE.md). The
   machine decisions over the block live in `scripts/verdict.py` and its tests, new in ENG-151. The search
   of the acceptance and bot tests found no test that reads an agent report's verdict text;
   `tests/acceptance/test_graph.py` builds ticket Rework sections with `### Required fixes`, a ticket
   format this ticket leaves unchanged, so existing tests are unaffected.

**Out of scope:** `scripts/verdict.py`, its tests and its allow rule (ENG-151), the driver and its
driver-written Rework (`scripts/run-pass.py`), manage.md's Driver handoff and the note on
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
  V[scripts/verdict.py, ENG-151]
  G -- "writes Required fixes / Spec gaps, then ## Verdict last" --> R
  G -- "self-check before returning; fix report until exit 0" --> V
  V -- "reads" --> R
  M -- "unparsed check (exit 3 = rerun once)" --> V
  R -- "verdict: word and keys route the gate table" --> M
  M -- "copies Required fixes items, applies criterion: n / new lines" --> T
```

The gate table's transitions are unchanged; only where the manager reads the verdict moves.

## Acceptance criteria

- [ ] (respec 1) `references/common.md` Reports states the block rules once: last lines, `## Verdict`
  heading, `verdict:` first, keys at most once except `pr:` and `fail:`, single-line values, the
  unparsed cases (including a failed cross-field rule) and that for the eight agents unparsed is
  handled like a missing report, the Required fixes and Spec gaps rules (who writes each, placement
  above the block, item form, suite `### <task id>` groups, `criterion: <n>:` and `criterion: new:`
  lines, the three tag forms), and the `verdict.py` self-check with what the agent does on exit 0, 3,
  and 2 or a failed call. No agent restates these rules differently.
- [ ] (respec 1) Each of the eight agents' Report section lists exactly its word set and keys from
  design/M4.md Contracts "Verdict block", with when each key is written, and points at the common.md
  self-check with its own agent name; no other agent's Report section asks for the block or the
  self-check.
- [ ] Scenario: a review whose every blocking finding is `(text)` ends with `verdict: REQUEST_CHANGES`,
  `text-only: yes`, and a Required-fixes item per finding carrying the replacement text; manage.md
  routes it as a text-only rework from that key.
- [ ] Scenario: an acceptance-test run with one impl-defect and one spec-gap failure ends with
  `verdict: SPEC_GAP` and a `## Spec gaps` section; manage.md sends the task to `needs_spec`, as the
  Re-spec route does today.
- [ ] (respec 1) Scenario: a suite FAIL with a stale-test in one task and an environmental failure in
  another writes one `fail:` line per task and Required-fixes items only under the stale-test task's
  `### <task id>` heading; manage.md's Rework for that task copies only that group's items, without
  the group heading, under `### Required fixes`.
- [ ] (respec 5) Scenario: a suite FAIL where one task has a stale-test and a spec-gap failure and a
  second task has an impl-defect and an environmental failure writes `fail: <first> spec-gap` with no
  group for the first task, and `fail: <second> impl-defect` with a group holding an item for the
  impl-defect failure only; both tasks' failures keep their own classes in the per-failure list.
  manage.md sends the first task to `needs_spec` with both of its failures as findings and reworks
  the second from its group. `agents/suite.md` states the class order spec-gap, impl-defect,
  stale-test, environmental, and no other statement of the suite's `fail:` key gives a different
  order or allows a second line per task.
- [ ] (respec 1) Scenario: tech-lead stopped by a non-fast-forward rejection after pushing one update
  PR and one new branch ends with `verdict: NEEDS_HUMAN_REVIEW` and one `pr:` line (for the update
  only), and its report text lists both pushed branches with their SHAs and the update's body state;
  manage.md records the update's head from the `pr:` line, runs Record origin's tip for both branches
  from the report text, and leaves the new branch's task `tested`.
- [ ] Scenario: a standalone ticket the ticket agent finds over ~400 lines ends with
  `verdict: NEEDS_DESIGN`; `pipelines/standalone.md` adds no row for it.
- [ ] (respec 1) manage.md Rework in place step 1 copies `## Required fixes` items verbatim for a
  review, acceptance-test, or suite bounce, builds the checklist as today for tech-lead, babysit,
  owner, and rebase, and applies each `criterion: <n>:` line by replacing item n and each
  `criterion: new:` line by appending, tagged `(rework N)`; `graph.sh set ... rework` still accepts
  the section (its unticked-item rule is met by the copied `- [ ]` items).
- [ ] (respec 1) manage.md Rules applies the unparsed-report rerun only to the eight block-writing
  agents, decided by the `verdict.py` exit; the rule for every other agent (simplify, rebase,
  babysitter, debugger, ...) stays the missing-output rule, so a report without a block from one of
  them is not rerun for that reason.
- [ ] (respec 1) No file under `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, or
  `README.md` names a verdict as `REQUEST CHANGES` or `NEEDS HUMAN REVIEW`; each statement that tells
  a reader to mark or read a spec-gate gap names `[owner]` / `[mechanical]` (open-question marks
  `owner` / `designer` unchanged); every statement of the missing-report rule includes the unparsed
  cases for the eight agents.
- [ ] (respec 1) Untested hotspots: each machine decision over the block is made by
  `scripts/verdict.py`, which every gate agent and the manager call, and is pinned by a case in
  `tests/acceptance/test_verdict.py` (ENG-151) that fails when the rule breaks: review
  `REQUEST_CHANGES` without `text-only:` or with `text-only: yes` while an item is not `(text)`;
  `IMPL_DEFECT` or `REQUEST_CHANGES` with no Required-fixes item; `NEEDS_SPEC` or `SPEC_GAP` with no
  Spec-gaps item; a `## Spec gaps` section on any word other than NEEDS_SPEC or SPEC_GAP (an
  IMPL_DEFECT acceptance-test report or a NEEDS_HUMAN_REVIEW
  tech-lead report that carries a Spec gaps section exits 3); a suite `fail:` classed stale-test or impl-defect without its `### <task id>`
  group, or a group for another task; a malformed `pr:` line; an implementer or docs word other than
  `needs_review` without `reason:`. Before writing prose, the implementer confirms each case exists
  in the integrated test file and returns `needs_spec` naming any that is missing. This ticket adds
  no script and no test of prompt wording (CLAUDE.md); the implementer's report lists each statement
  changed in Scope items 3, 4, and 5 with its file and section.
- [ ] (respec 5) Every `verdict.py` call the change writes (the common.md self-check and manage.md
  Rules) has the Call shape of manage.md Plugin script calls: `python3` followed by the quoted
  `"${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py"`, so no statement of the call disagrees with the shape
  the allow rules match.
- [ ] Existing tests pass unchanged (`commands.unit`, `commands.acceptance`).
- [ ] `CHANGELOG.md` `## Unreleased` has an entry describing the block, sections, and self-check.
- [ ] No INVARIANTS.md regressions: no step adds a PR open, un-draft, or merge path; plugin files are
  referenced only as `${CLAUDE_PLUGIN_ROOT}/...`.

## Open questions

none

## Re-spec 1 - 2026-11-23

- Underspecified: no test pinned the cross-field rules (owner decision (g)); the Rules rerun reached agents that write no block; tech-lead facts the block cannot carry, Rework copy for non-reporting gates and the suite group heading, and the gap-tag search wording were open.
- Changed: agents and the manager call `verdict.py` (Depends on ENG-151); `criterion: <n>:` / `criterion: new:` per decision (h); the unparsed rule covers the eight agents only; tech-lead keeps pushed-branch and body-state text above the block; Rework copies items only for review, acceptance-test, and suite; criteria 1, 2, 5, 6, 8-11 updated.
- No branch work exists yet.

## Re-spec 2 - 2026-11-23

- Gate 3: ENG-151 now allows `pr:` on any tech-lead word and lets suite and review BLOCKER omit `sha`/`environment`/`tip`, matching this ticket; word precedence is pinned by ENG-151's rule that Spec gaps appear only with NEEDS_SPEC or SPEC_GAP.
- Changed: Scope 4 adds the `agents/spec-gate.md` Report back site; the hotspot criterion names the precedence case.
- No branch work exists yet.

## Re-spec 3 - 2026-11-23

- Gate 4: review word precedence with both findings and spec gaps; section placement against ENG-151's "Required fixes last" rule; suite `environment:` and review `tip:` stricter than ENG-151; a hotspot criterion overstating ENG-151's rule; a missed gap-tag site.
- Changed: Scope 1 (one of the two sections, Spec gaps only on NEEDS_SPEC/SPEC_GAP), Scope 3 review and suite keys, Scope 4 site list, the hotspot criterion.
- No branch work exists yet.

## Re-spec 4 - 2026-11-23

- Gate 5: a hotspot case ENG-151 has no fixture for; the headless allow-rule assumption was unlisted; the ticket agent's overlap outcome fit no word.
- Changed: Unverified assumptions; Scope 3 widens `NEEDS_DESIGN` to "no ticket written" (overlap included); the hotspot criterion.
- No branch work exists yet.

## Re-spec 5 - 2026-11-27

- Review 8: no class precedence for a suite task with failures of more than one class while verdict.py allows one `fail:` per task; the self-check and Rules `verdict.py` call was unquoted, against manage.md's Call shape [mechanical].
- Changed: Scope 2 suite bullet (order spec-gap, impl-defect, stale-test, environmental; group items and re-spec findings for the lower classes; suite.md and manage.md Re-spec route sites); Scope 1 Self-check and Scope 5 Rules give the quoted call; two new criteria.
- Branch work at ca85b97 stands; the rework edits `agents/suite.md` Report back, manage.md Re-spec route's suite findings, and the two `verdict.py` call lines in `references/common.md` and manage.md Rules.
