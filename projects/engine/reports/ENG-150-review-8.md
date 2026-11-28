# ENG-150 review 8

- Branch: eng-150-gate-verdict-block, reviewed tip ca85b97a920f7ff63f3e5133529fbb2a55bf9293, base origin/main (e385c63)
- Mode: full review (first review of this branch)
- Scratch: worktrees/review-eng-150-gate-verdict-block
- UI inspection: not run (no browser UI; `commands.preview` is empty)

## Blocking findings

None in the code against the ticket as written. The verdict is NEEDS_SPEC because of the gaps below.

## Spec gap details

- Scope 2 suite bullet - agents/suite.md:61-62 (Report back, `fail:` key). The ticket and design/M4.md
  say "one `fail: <task id> <class>` per failing task", and `scripts/verdict.py` (its "each task id in
  one `fail:` at most" rule, pinned by the `more than one fail:` row in
  tests/acceptance/test_verdict.py:269) rejects a second line for a task. Nothing says which class to
  write when one task has failures of two classes. A suite has to guess, and both guesses misroute:
  - Task with a stale-test and a spec-gap failure. `spec-gap` forbids a `### <task id>` group, so the
    stale-test fix cannot be written. `stale-test` sends a task with an open spec question to rework
    instead of `needs_spec`.
  - Task with a stale-test and an environmental failure. Either the rerun-once route or the rework
    route is lost.

  The spec must state a class precedence for a task with mixed failures and say what happens to the
  lower-class failures. One option mirrors the acceptance-test rule ("any spec-gap makes SPEC_GAP"):
  spec-gap over impl-defect over stale-test over environmental. The other failures would stay in the
  per-failure list and, when the class is impl-defect or stale-test, every stale-test or impl-defect
  failure becomes an item in the group. The ticket agent decides in a re-spec. This is a behavior
  decision, so the gap is untagged, not mechanical. The implementer flagged it too (report 7,
  Out-of-scope findings).
- Scope 1 Self-check and Scope 5 Rules - references/common.md:379 and commands/manage.md Rules
  (`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py ...`, unquoted). The same file's Plugin script
  calls, Call shape (commands/manage.md:21-24), says an allow-listed `.py` call is `python3` followed
  by `"${CLAUDE_PLUGIN_ROOT}/scripts/<script>"` (quoted), and that "The allow rules match only that
  shape". The ticket dictates the unquoted form for common.md. The two statements of one call shape
  now disagree, which breaks the "Rules agree across agents" invariant. Fix: change Scope 1's
  self-check call (and so the Rules call) to the Call shape form,
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py" <agent> <report path>`. [mechanical]

## Acceptance criteria

1. common.md states the block rules once: **pass**. See references/common.md:270-307, `### Verdict
   block`. It covers last lines, heading, `verdict:` first, the repeatables, single-line values, the
   unparsed cases (cross-field included), the eight agents' unparsed equals missing, who writes
   Required fixes and Spec gaps and where, item form, suite groups, `criterion:` lines, the three tag
   forms, and the self-check on exit 0, 3, and 2 or a failed call. No agent restates them differently;
   each agent points at common.md.
2. Each agent's Report section lists its words and keys and points at the self-check under its own
   name: **pass**. spec-gate, ticket, implementer, docs, review, acceptance-test, suite, and tech-lead
   each match the design table, with when each key is written; 8 self-check pointers in all. No other
   agent asks for the block.
3. Text-only review scenario: **pass**. review.md Report back gives `text-only: yes` when every
   finding is `(text)`, and each item carries the replacement and the `(text)` mark, which is what
   verdict.py checks ("contains `(text)`"). manage.md Gate order table and Text-only bullet route
   from `text-only: yes`.
4. Acceptance-test with one impl-defect and one spec-gap failure: **pass**. acceptance-test.md says
   any spec-gap gives SPEC_GAP with `## Spec gaps`, and manage.md Re-spec route sends `verdict:
   SPEC_GAP` to `needs_spec`.
5. Suite with a stale-test in one task and an environmental failure in another: **pass** for the
   scenario as named. suite.md writes one `fail:` per task, groups only stale-test and impl-defect
   tasks, and manage.md Rework step 1 copies only that group, without its heading. A task with failures
   of more than one class is the open gap above.
6. Tech-lead non-fast-forward after one update PR and one new branch: **pass**. tech-lead.md gives a
   `pr:` line only for PRs and lists the pushed branches with their SHAs and body state above the
   block. manage.md records the `update` `pr:` head, runs Record origin's tip from the report text,
   and leaves the new branch `tested`.
7. Standalone ticket over ~400 lines gives `NEEDS_DESIGN` and standalone.md adds no row: **pass**.
   See ticket.md and pipelines/standalone.md:49.
8. Rework in place step 1: **pass**. Items are copied verbatim for review, acceptance-test, and suite
   (suite: only that task's group), and the other gates build the list as today. `criterion: <n>:`
   replaces an item and `criterion: new:` appends one, both tagged `(rework N)`. The copied `- [ ]`
   items meet graph.sh's unticked-item rule.
9. Rules rerun only for the eight agents, decided by the verdict.py exit: **pass**. See manage.md
   Rules. Other agents keep only the missing-output rule.
10. No `REQUEST CHANGES` or `NEEDS HUMAN REVIEW` left, gap tags use `[owner]`/`[mechanical]`, and the
    missing-report rule covers unparsed: **pass**. A grep of agents/, commands/, pipelines/,
    references/, docs/, and README.md finds no old names. The remaining `owner`/`designer` marks are
    open-question marks (ticket.md:263). The rule is stated in common.md and manage.md Rules, and
    both include unparsed.
11. Untested hotspots pinned by test_verdict.py: **pass**. Every case named is a row of
    `RulesTest.test_broken_rules_name_the_rule` (tests/acceptance/test_verdict.py:224-275). The
    implementer's report lists the Scope 3, 4, and 5 statements.
12. Existing tests pass unchanged: **pass** for `commands.unit` (113 run, OK, 36 skipped; I ran it).
    `commands.acceptance` is **unverified**: review does not run it, and it is acceptance-test's to
    run. No test file is in the diff.
13. CHANGELOG entry: **pass**. CHANGELOG.md:5 describes the block, the sections, and the self-check;
    I reread it against the whole diff and every clause holds.
14. No INVARIANTS regressions: **pass**. No PR open, un-draft, or merge path is added. Every new path
    is `${CLAUDE_PLUGIN_ROOT}/...`.

## Invariants touched

- Rules agree across agents: holds, except the call-shape disagreement under Spec gaps. I checked
  each new statement against every other: the word sets against verdict.py WORDS, section placement
  against the verdict.py grammar, the tech-lead hotspot vs. Spec-gaps placement, and the manage.md
  routes against what each agent returns.
- Merging stays gated: holds.
- Plugin paths stay portable: holds.
- The other invariants' Paths are not touched.

## Checklist (REPO.md Review checklist, spec-checklist.md)

- REPO.md field or section format change: none. No migration is needed.
- `${CLAUDE_PLUGIN_ROOT}` paths: yes.
- Rules consistency grep: done (above).
- CHANGELOG Unreleased entry: present.
- Engine prompts:
  - Each new step is traced to who runs it. The self-check is run by each agent; the Rules check is
    run by the manager, which has the report path from `next.sh report`.
  - Headless: the allow rule `Bash(python3 $scripts/verdict.py *)` exists in scripts/allow.sh:76.
    That it works headless is the ticket's listed Unverified assumption.
- Key surfaces: the CONTEXT.md verdict-words line is the ticket's On merge item. No contract name
  differs from design/M4.md Contracts.
- Scope: no Out of scope item is implemented. No open question is answered with an invented constant.

## Lint

`commands.lint`: exit 0 (no issues).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section is skipped.

## Non-blocking notes

- commands/manage.md Gate order table: the acceptance-test row now routes `tested (PASS)` and has no
  outcome for `SKIPPED`. The manager does not launch acceptance-test when there is no harness
  (manage.md:708-713), so the word is not reached today.
- commands/manage.md Batch gate step 4: a tech-lead `NEEDS_HUMAN_REVIEW` from a failed `pr.sh create`
  can carry `pr: ... new` lines for PRs opened lower in the stack. Neither NEEDS_HUMAN_REVIEW route
  ("before pushing, no `pr:` lines" and "after a non-fast-forward") covers recording them. There was
  no route at the base either, so this is pre-existing, but the block now makes the case visible.
- manage.md Rules reruns an unparsed tech-lead report once, like any missing report. Tech-lead may
  already have pushed. This rule was the same at the base for missing reports, and the design's
  driver never reruns tech-lead. Consider stating the same for the manager in a later ticket.

## Out-of-scope findings

- CHANGELOG.md:10-11 hold the `verdict.py` entry twice, and both say "Nothing calls it yet". That is
  already untrue on main (scripts/run-pass.py:110-118 loads it), and this branch adds more callers.
  The duplicate `question-bot.sh start --only` entry is also on main.

## Coverage

- Reviewed in full:
  - every file in the diff: CHANGELOG.md, agents/{acceptance-test,docs,implementer,review,spec-gate,suite,tech-lead,ticket}.md, commands/manage.md, pipelines/standalone.md, references/common.md
  - read against scripts/verdict.py (header and rules), tests/acceptance/test_verdict.py,
    scripts/next.sh (`gaps`, which goes by path, not report text), and scripts/allow.sh
- Grepped every other reader of verdict text in agents/, commands/, pipelines/, references/, docs/,
  README.md, scripts/, bot/, and tests/. Only verdict.py and its test read the block.
- No REVIEW.md. No UI. No LSP use (prose diff).
- Not run: `commands.acceptance` (acceptance-test's gate).

## Spec gaps

- agents/suite.md:61-62 - no class precedence for a task whose suite failures fall into more than one class, while verdict.py allows one `fail:` per task; the ticket agent must state the precedence and where the lower-class failures go
- references/common.md:379 and commands/manage.md Rules - the verdict.py call is unquoted, but manage.md Plugin script calls says the allow rules match only `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<script>"`; Scope 1 should give the quoted form [mechanical]

## Verdict
verdict: NEEDS_SPEC
tip: ca85b97a920f7ff63f3e5133529fbb2a55bf9293
