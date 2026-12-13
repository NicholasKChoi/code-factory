# ENG-231 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-231-next-py-chat-design-wait.md

## Summary

ENG-231, "Port next.sh to Python and block a chat-mode design stage whose handoff is open". This is a Bug in the scripts component, Milestone none, Risk high. It is about 340 business LOC and depends on nothing. Source: GitHub issue #310 plus the owner's scope comment on it.

**Cause.** Rule 1 of `scripts/next.sh` treats a milestone record as blocked only when `waiting` is non-empty and every item in it is still open. The script never reads PROJECT.md, so it cannot see `designQuestions`. Under chat mode the waiting list is always empty, so a drive pass always prints `pick: milestone <id>` and exits before the tagged-item and `wait` rules.

**Fix.**
- A new stdlib `scripts/next.py`: a state reader plus one ordered decision table in code.
- `scripts/next.sh` becomes a thin wrapper, so no caller, allow rule, or migration changes.
- The new rule: the record counts as blocked when all of these hold:
  - the call is a drive pass (`CODE_FACTORY_DRIVE_PASS=1`) in plain form;
  - `designQuestions` is `chat`;
  - the step is before `3 tickets`;
  - an open or queued `handoff` item's first `blocks` token is exactly the milestone id.
- commands/manage.md gets the matching rule-1 sentence, and the **design** terminal now says its handoff is filed with `blocks=<milestone id>`. That second change makes the producer guarantee the cell the rule reads. manage.md must not grow in bytes, because of the ENG-230 ratchet.
- The docs/guide.md chat paragraph and `pick: wait` sentence are updated, and so is the `scripts/declines.py` docstring.

**Criteria (10).**
1. Regression: a forced `run` comes ahead of a chat-blocked milestone. Fails at the base.
2. `wait` when nothing else can move. Fails at the base. Also the boundary cases that keep the milestone pick: env var not `1`, board mode or no `designQuestions`, ticket stages, no matching handoff (a longer id sharing the prefix, a decision item, an answered handoff).
3. An unknown `designQuestions` value exits 1, but only when the rule could fire.
4. Parity: `tests/acceptance/test_next.py` stays unchanged and passes, and the mutation check breaks each table rule once.
5. Property test: a forced pick is never starved.
6. Property test: `wait` is printed only when nothing can move.
7. The wrapper plus lint.
8. Review-read prose and docs.
9. manage.md does not grow in bytes.
10. No invariant regressions.

## Diagrams

One Mermaid flowchart of the pick path (read, then the decision table rows in order, then the stdout record and drive-loop's action), with the new blocked condition marked. It is included because the pick drives drive-loop's control loop.

## Open questions

- owner: which generator the property tests use. I checked whether Hypothesis is usable, and it is not without new setup:
  - The sandbox has no `pip` (`python3 -m pip` is missing; REPO.md Tooling gaps already notes there is no python3-venv).
  - The CI acceptance job installs nothing.
  - PROJECT.md Decisions makes plugin scripts stdlib-only.

  Option A: use Hypothesis. That needs a pinned test requirements file, an install step in CI, a Tooling gaps entry, and the tests skipping locally, so they could not be run or mutation-checked locally. Option B: a stdlib seeded `random.Random` generator, which runs everywhere. Recommended: B.

## Overlap with existing tickets

- ENG-230 (sibling): its ratchet fails on any growth of commands/manage.md. Scope here requires no net byte growth: the added words are paid for by tightening the same rule bullet. So both can merge in either order and there is no Depends on.
- ENG-225 changes scripts/drive-loop.sh. This ticket leaves drive-loop.sh and its tests alone, so the two files sets do not meet.
- ENG-229 (scripts/ticket-lint.py, agents/ticket.md): disjoint files.

Lint warnings left standing:
- `sibling-overlap` with ENG-224 on `scripts/next.sh`: ENG-224 names next.sh only in its "left unchanged" list (auto-filers that file no item), and it stays true here because the wrapper files nothing.
- `sibling-overlap` with ENG-223, 224, 225, 226, 227, 228 on `docs/guide.md`: guide.md is a REPO.md `hubFiles` entry, so no dependsOn is added; the rebase agent resolves those conflicts.
- `review-only` on criterion 8: it covers prompt, doc, and docstring prose that no test can run.
- `open-question`: the question decides only the test tooling, not main-path behavior.

Checks: ticket-lint with `--graph` and `--spec` reports no errors. No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-231-next-py-chat-design-wait.md
risk: high
questions: 1
