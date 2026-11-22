# ENG-129: The mutation record is keyed by break, and review checks every added test against it

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/**`, `references/**` match `agents/implementer.md`, `agents/acceptance-test.md`, `agents/review.md`: the unit a mutation check covers and the shape of the mutation record must read the same in both agents that write it and in review, which reads the implementer's); Merging stays gated (`agents/**`: the edits add no PR open, un-draft, or merge step); Plugin paths stay portable (`agents/**`: any plugin file the edits name is written as `${CLAUDE_PLUGIN_ROOT}/...`)
- **Unverified assumptions**: none
- **LOC estimate**: 25 (prose only: `agents/implementer.md` Unit tests and Report back, `agents/acceptance-test.md` Run and Report back, `agents/review.md` test checks, `CHANGELOG.md`)
- **Depends on**: ENG-125
- **On merge**: none
- **Source**: GitHub issue #181; discovery/standalone-2026-11-21-12.md

## Context

The Report back "Mutation checks" item in `agents/implementer.md` and `agents/acceptance-test.md` is keyed by test ("per test, and per row, case, assertion, the break you made"), so a test for which no break was ever made (or whose break it did not fail) leaves no line to be missing: the report reads complete while a test went unchecked. `agents/review.md` only says it judges an implementer-run spec "by its run and mutation record" and names no check that every added test has a failing break, so nothing catches the gap. This changes prompt prose only: no behavior the factory's users see, no script.

## Scope

End state after ENG-124 and ENG-125: the two agents' mutation paragraphs and Report back Mutation checks items already name the alternative substituted per stated choice and say the checks ran in the `mutate-<id>` scratch with the task checkout unchanged. Edit those paragraphs and items in place; do not restate what those tickets add.

**The checked unit.** One unit is used, worded the same, in all three agents: each test the agent adds, and each table row, claimed case, or assertion it adds or changes (in an added test or a pre-existing one). A pre-existing test's rows, cases, and assertions the agent leaves untouched are not in it. For review, "the agent" is the diff.

- `agents/implementer.md` Unit tests, mutation paragraph (opens "For each test you write"): state its scope as the checked unit above, so the paragraph and the record cover the same items. The acceptance-spec paragraph's "the same as to a unit test" still holds.
- `agents/implementer.md` Report back, Mutation checks item: key the record by break, one entry per break: the file and symbol broken, the test, row, claimed case, or assertion it was run against, and the assertion that failed. Then every item of the checked unit is matched to a break that failed it on its own check. An item no break failed is rewritten or deleted before the report (as the mutation paragraph already requires), so the record has no unmatched item and no "unchecked" section. Keep the per-choice alternative naming and the scratch statement.
- `agents/acceptance-test.md`, mutation paragraph in Run and Report back, Mutation checks item: the same two changes, for the tests it writes (its record covers its passing tests, as today).
- `agents/review.md`, the test checks (near "Every pre-existing test the diff edits" in `## 1. Contract`, or in the Bar's always-blocking `test` list): review matches the checked unit of the diff against the implementer's record, for the tests the implementer wrote. Review runs before acceptance-test, so on a first review every test in the diff is the implementer's; on a later review, the tests an earlier acceptance-test report of this ticket (`$PROJECT_DIR/reports/<id>-acceptance-test-<n>.md`) names as its own are out of this check, and acceptance-test's own record stays its own check, as today. The implementer's record is the Mutation checks of every implementer report of the ticket (`$PROJECT_DIR/reports/<id>-implementer-<n>.md`), since a rework report covers only what it re-ran: an item counts as matched when any of those reports has a failing break for it, but a break recorded before a later edit of that item's test or of the code it was run against does not match it. In delta mode the check covers the items the delta adds or changes, and the newest implementer report must hold their breaks. An item with no entry in the record, or whose only break failed on a setup error, a timeout, another row, or another assertion, is a blocking `test` finding. Review reads the record; it runs no mutation for this check.
- Reread `agents/review.md`'s other mentions of the record (the "judge an implementer-run spec by its run and mutation record" sentence in the delta/acceptance paragraph, and the Bar item on "a mutation check that a different assertion caught") against the new check and fix any it makes untrue.
- Other statements of the unit or the record's shape: grep `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` for "mutation" and fix any the change makes untrue; the search at ticket time found `references/common.md` Tests and Processes (the rule and "review checks that record", not the record shape), `agents/spec-gate.md`, and `agents/ticket.md` mentions that need no change, so expect none there.
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** the rejected-alternative requirement (ENG-124), the scratch checkout (ENG-125), review checking acceptance-test's record, any script, a test of prompt wording (CLAUDE.md forbids one).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) `agents/implementer.md` and `agents/acceptance-test.md` each key the mutation record by break (what was broken, what it was run against, the assertion that failed) and require every item of the checked unit to be matched to a break that failed it, with an unmatched item rewritten or deleted before the report so the record lists none; neither agent's record or mutation paragraph describes an "unchecked" entry. ENG-124's alternative naming and ENG-125's scratch statement are still present.
- [ ] (respec 1) The checked unit (each test added, and each row, claimed case, or assertion added or changed, in added or pre-existing tests) reads the same in the implementer's mutation paragraph and record, acceptance-test's mutation paragraph and record, and review's check; a pre-existing test's untouched rows, cases, and assertions are outside it in all three.
- [ ] (respec 2) `agents/review.md` makes an item of the checked unit in a test the implementer wrote that has no failing break in the implementer's record, or whose only break failed on setup, a timeout, another row, or another assertion, a blocking `test` finding; it says which tests are the implementer's (every test on a first review; on a later review, all but those an earlier acceptance-test report of the ticket names as its own) and does not ask for acceptance-test's record. It says the record is every implementer report of the ticket: a failing break in any of them matches an item unless that item's test or the code the break was run against changed after it was recorded, and in delta mode the newest implementer report holds the breaks for the delta's items.
- [ ] No agent, command, pipeline, reference, or doc states the checked unit or the shape of the mutation record in a way the change makes untrue.
- [ ] `python3 -m unittest discover -s bot/tests` and `python3 -m unittest discover -s tests/acceptance` pass with every pre-existing test keeping its assertions; no test asserts prompt wording.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: the record both listed "unchecked" items and listed none; "every test the branch adds or edits" widened the rule past "each test you write" without deciding it; review's check read only the implementer's record, though acceptance-test also writes tests.
- Changed: one checked unit (tests added; rows, cases, assertions added or changed) worded the same in all three agents, the implementer's Unit tests paragraph included; an unmatched item is rewritten or deleted so the record has none; review checks only implementer-written tests against the implementer's record (acceptance-test's tests named by its earlier report excluded) and leaves acceptance-test's record its own.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-21

- Underspecified: review's check did not say which implementer report is the record, so after a rework (whose report covers only what it re-ran) a test from the first run had no entry in the latest report.
- Changed: the record is every implementer report of the ticket; any failing break matches unless the item's test or the broken code changed after it; in delta mode the newest report holds the delta's breaks. Scope's review bullet and criterion 3 updated. Invariants now also names Merging stays gated and Plugin paths stay portable (their Paths match `agents/**`).
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-21 (review, text)

Review tip passed by no earlier gate. Findings (reports/ENG-129-review-8.md):

1. `CHANGELOG.md:5-7` (text): the entry claims every test they *change* needs a break; the agents only check added tests plus added or changed rows, cases, assertions.

### Required fixes
- [x] Replace the whole CHANGELOG entry with this text, verbatim:
  "- The implementer's and acceptance-test's mutation record is now keyed by break (file and symbol broken,
    the test, row, case, or assertion it was run against, the assertion that failed), and every test they
    add, and every row, case, or assertion they add or change, must match a failing break before they
    report. Review checks each such item in the implementer's tests against the implementer's reports and
    files a blocking `test` finding for one with no failing break."

## Rework 2 - 2026-11-22 (rebase)

PR #191 conflicts with main after a sibling PR merged (CHANGELOG.md, commands/manage.md). No defect in this task's own diff; every earlier gate passed tip 471aacf973a9957474cc4242e29c7c1e561c3adb.

### Required fixes
- [ ] Rebase the branch onto origin/main, resolving the CHANGELOG.md and commands/manage.md conflicts so both sides' entries and text stay; change nothing else.
