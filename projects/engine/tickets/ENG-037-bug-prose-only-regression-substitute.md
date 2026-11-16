# ENG-037: Say what replaces the regression test for a Bug fixed in prompt prose only

- **Type**: Chore
- **Component**: templates
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 30 (prose in templates/ticket.md, agents/ticket.md, agents/implementer.md, agents/review.md, commands/manage.md; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Ticket template: say what replaces the regression test for a Bug whose change is prompt prose only"; found by review of ENG-031

## Context

Every Bug ticket must name a regression test that fails at the base (agents/ticket.md, For a bug; agents/implementer.md, run the regression test against the base; agents/review.md, By ticket Type, Bug). When the fix is only prose in a command, agent, or pipeline file, no test reads that prose, so nothing can fail at the base. The gates then have no defined substitute: review ENG-031 could only note "no regression test is possible" and decline to file a `test` finding. This is a gap in the gate rules, not a change to what the factory does for code.

Why Chore (respec 1): the change adds no new requirement on any ticket that can carry a regression test, and changes no command, script, state file, or output format. It fills a case the gate rules leave undefined today (a prose-only Bug, where review has no record to check) with the closest equivalent of the existing rule. What the owner sees from the factory for every Bug with runnable code, and for every Feature, Chore, and Docs ticket, is unchanged.

## Scope

State one rule, in the same terms, in the four places that touch the regression test. The rule: when the change is prompt prose only (no script, migration, or code that a test can run), the ticket says so in Context and the base-failing regression test is replaced by a base reading. The ticket's criterion names the scenario (a concrete input state) and the behavior the corrected prose must produce for it, which the prose at the base does not. The implementer's report quotes the base prose (with its file and the base SHA) that gives the wrong behavior for that scenario and the changed prose that gives the right one. Review checks that record in place of the failing-test record; a missing record, or a base reading whose quoted base prose already gives the right behavior, is a `test` finding, as a missing or passing-at-base regression test is today.

- `templates/ticket.md`: the Acceptance criteria section (or the Type comment for Bug) carries the rule so an author reading only the template sees it.
- `agents/ticket.md`, For a bug bullet ("A criterion names the case a regression test must cover, one that fails at the base"): add the prose-only alternative, including that Context states the change is prose only. A bug with any runnable code in the fix still gets the regression test.
- `agents/ticket.md`, the RCA bullet ("When the Source is an RCA ... A criterion names the test the RCA says must fail before the fix") (respec 1): a prose-only Bug sourced from an RCA follows the same prose-only alternative, so the two bullets do not contradict each other.
- `agents/implementer.md`: the "On a Bug ticket, also run the regression test ... against the base" step and the Bug ticket line of the report list: say what the implementer does and records for a prose-only Bug. (respec 1) A prose-only Bug creates no `regress-<id>` scratch checkout; the implementer reads the base prose with `git show <base>:<path>`. A Bug with runnable code keeps the scratch-checkout steps as they are.
- `commands/manage.md`, the scratch-checkout table row `implementer (Bug regression check)` (respec 1): reword it so it reads as made only when a regression test runs, not for a prose-only Bug.
- `agents/review.md`, By ticket Type, Bug: say what record review requires for a prose-only Bug and that a missing or non-discriminating one is a `test` finding (a base reading that the base prose already satisfies is the same finding as a regression test that passes at the base).
- `CHANGELOG.md` `## Unreleased`: one entry.
- Search the docs (README.md, docs/, pipelines/, commands/) for statements that every Bug needs a base-failing test with no exception; fix any found.

**Out of scope:** changing the regression-test requirement for a Bug with runnable code; any gate for Feature, Chore, or Docs tickets; a mechanism that tests prompt prose automatically; edits to `scripts/ticket-lint.py`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) templates/ticket.md, agents/ticket.md, agents/implementer.md, and agents/review.md each state that a Bug whose change is prompt prose only has a base reading in place of the base-failing regression test, and each of the four statements carries all three of: (a) the ticket's Context says the change is prose only; (b) the criterion names a concrete input scenario and the behavior the corrected prose must produce for it; (c) the implementer's report quotes the base prose, with its file and the base SHA, and the changed prose, and review treats a missing or non-discriminating record as a `test` finding.
- [ ] The rule says a Bug with any runnable code in the fix still names a regression test that fails at the base.
- [ ] (respec 1) agents/ticket.md's RCA bullet applies the same prose-only alternative to a prose-only Bug sourced from an RCA.
- [ ] (respec 1) agents/review.md, By ticket Type, Bug, names `test` as the finding for a missing base reading and for one whose quoted base prose already gives the right behavior.
- [ ] (respec 1) agents/implementer.md says a prose-only Bug creates no `regress-<id>` scratch checkout and reads the base prose with `git show <base>:<path>`, and commands/manage.md's scratch-checkout table no longer reads as making `regress-<id>` for a prose-only Bug.
- [ ] No README, docs, pipeline, or command text states that every Bug needs a base-failing test without this exception.
- [ ] Pre-existing tests keep their assertions; `commands.lint` and `commands.unit` pass.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: Scope missed the agents/ticket.md RCA bullet and the implementer's `regress-<id>` scratch step (and its commands/manage.md table row); the first criterion was not observable; the review finding type was implied; Chore was not justified.
- Changed: added the RCA bullet, the no-scratch `git show` base reading, and the manage.md row to Scope; replaced the first criterion with three required elements; named `test`; added a Why Chore line to Context.
- No branch work exists yet; nothing to keep.

## Rework 1 - 2026-11-15 (review, text)

Review passed at no gate before; bounced at review on tip 9f1c83d2eff671617fc8008de198ffd166979bbb. Criteria unchanged; the
first criterion is already the corrected end state. Review report: reports/ENG-037-review-1.md.

Findings:

- agents/review.md:94-97 lacks element (b) (the criterion names a concrete input scenario and the behavior the corrected prose must produce). (text)
- agents/implementer.md:78-82 and :120-121 lack the statement that review files a `test` finding for a missing or non-discriminating record. (text)

Required fixes:

- [ ] agents/review.md Bug bullet: replace "the record is instead the scenario, the base prose quoted" with "the criterion names a concrete input scenario and the behavior the corrected prose must produce for it, and the record is instead that scenario, the base prose quoted". Keep: Context says prose only; base prose quoted with file and base SHA; changed prose quoted; a missing record or base prose that already gives the right behavior is a `test` finding; a Bug with runnable code still needs the failing test.
- [ ] agents/implementer.md report-list line (~78-82 and ~120-121): append "...and the changed prose quoted; review files a `test` finding for a missing record or base prose that already gives the right behavior." Keep: scenario, base prose with file and base SHA, changed prose, `git show <base>:<path>`, no `regress-<id>` checkout, `needs_spec` when the base prose is already right.
- [ ] templates/ticket.md: remove one of the two blank lines after the new comment before `## Open questions` (non-blocking).
