# ENG-205: Say that data in a source file is runnable where the review-only exception is stated

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; State upgrades are never skipped; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 10 (one sentence in the `review-only` header paragraph and in the `review-only` message of `spec_checks` in `scripts/ticket-lint.py`, one sentence each in `agents/ticket.md` and `agents/spec-gate.md`; no business logic)
- **Depends on**: ENG-203, ENG-179, ENG-196
- **On merge**: none
- **Source**: GitHub issue #263

## Context

The `review-only` warning misleads ticket writers today: the message `spec_checks` prints in `scripts/ticket-lint.py`, its header docstring paragraph, `agents/ticket.md` Write (the carve-out bullet for "text no test can run") and `agents/spec-gate.md` item 2 all say a criterion on text no test can run (a prompt, a doc, a prose-only Bug's prose) may keep its review-checked form, and none says that data held in a source file (a list, a table, a set) is runnable, so the writers of two pack tickets kept a review-checked "the list covers the whole real-world set" criterion over TypeScript data and spec-gate bounced each for a re-spec. The lint's tests (`test_review_only_criteria_warn_per_phrasing` and its siblings in `tests/acceptance/test_ticket_lint_spec.py`) assert only the warning code and line, never what the message tells the writer, and the same parenthetical in spec-gate item 2 means the gate catches the case only by the reviewer's own judgment, after the writer was misled. The fix touches one script message (runnable, so it gets a regression test) and the same sentence in two agent prompts (prose, review-checked against the input scenario below).
Docs: `scripts/ticket-lint.py` header docstring, `review-only` paragraph

## Scope

No change to which criteria trigger `review-only`; only what the warning and the rule statements say.

- `scripts/ticket-lint.py`, the `review-only` message in `spec_checks`: also say that data held in a source file (a list, a table, a set) is runnable and is proven by a test that loads it, not by a reviewer reading it, and that a criterion claiming such a set is complete ("covers every X") fixes the set's size and its boundary cases in Scope so a test can assert them.
- `scripts/ticket-lint.py` header docstring, the `review-only` paragraph: the same statement, so the usage text and the printed message agree. ENG-203 edits the `sibling-overlap` paragraph of the same docstring; this edit leaves that paragraph as ENG-203 leaves it.
- `agents/ticket.md` Write, the bullet that keeps the review-checked form for text no test can run: the same statement, next to the carve-out. Its "Logic a reviewer would have to check by eye" bullet, whose "(a prompt, a config, a doc)" is about decision logic moved into a script on a `high` ticket, needs no edit; the new sentence must not contradict it.
- `agents/spec-gate.md` item 2 (Testable criteria), the sentence that lets a criterion on text no test can run be reviewer-confirmed: the same statement, so the writer's rule and the gate's rule agree. Item 16's "text no test can run (a prompt, a config, a doc)" is the high-risk decision-logic rule and stays.
- `tests/acceptance/test_ticket_lint_spec.py`: a regression test that the `review-only` warning's message states the data rule above, next to the existing `review-only` tests and on their `lint` helper.
- Searched the agent, command, pipeline, reference, template, docs, README, and test files for other statements of the carve-out and for the `review-only` message: only the sites above state it (the guide in docs names `ticket-lint.py` only in its component table, with no claim about the rule). The existing `review-only` tests assert the warning code and line, not the message, so they keep their assertions.

**Out of scope:** changing which criteria the `review-only` pattern matches; any mechanical detection of data-in-source criteria; the `high`-risk decision-logic bullets named above.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A regression test on `ticket-lint.py` lints a ticket with a review-only criterion and fails unless the printed `review-only` message states that data in a source file is runnable and needs a test, and that a criterion claiming a set is complete fixes the set's size and boundary cases in Scope; the test fails at the base. (respec 1)
- [ ] Input scenario for the prose sites (`agents/ticket.md` Write, `agents/spec-gate.md` item 2, the `review-only` docstring paragraph): a ticket whose criterion says a list held in a TypeScript source file covers a whole real-world set, marked review-checked. The corrected prose tells the writer (and the gate) that this criterion is on runnable data and needs a test, with Scope fixing the set's size and boundary cases; the base prose lets it keep its review-checked form. The implementer's report quotes each base sentence (file and base SHA) and its changed sentence, and the three statements say the same thing about data in a source file. (respec 1)
- [ ] The set of criteria that trigger `review-only` is unchanged: every pre-existing test of the check keeps its assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: the ticket was typed Chore although it changes owner-visible script output (the `review-only` message) because that message misleads writers today, and criterion 1 pinned one word of the message.
- Changed: retyped to Bug (Milestone none) with the cause, why tests and gates missed it, and a `Docs:` line in Context; criterion 1 now requires the message to state the data rule and fail at the base; the prose sites got an input-scenario criterion with a base/changed prose record.
- Branch work: none yet (no branch); Depends on unchanged.
