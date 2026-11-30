# ENG-196: Tag a backlog item `(standalone chore)` only under the ticket agent's Chore test

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 12 (prose only: the Triage paragraph in `commands/manage.md`, the recommended-pipeline sentence in `agents/discovery.md`, the backlog-pairing sentence in `agents/retro.md` Propose)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #261

## Context

`agents/ticket.md` Write and `agents/spec-gate.md` item 13 define a Chore as a change to nothing the owner or a user sees (rendered output, a message, owner-visible script output, and no pre-existing test assertion edited), but the stages that choose a backlog tag use a looser test: `commands/manage.md` Triage recommends "a chore when no visible behavior changes", `agents/discovery.md` lists `standalone chore` as a pipeline without defining it, and `agents/retro.md` gives no tagging rule for the backlog item it pairs with a lesson. In one game-mvp window three items were tagged `(standalone chore)` although they change what users see (a visible horizontal scroll fix, a copy pass, a new wake-lock behavior); each cost a ticket run, and two cost an extra owner question because the owner followed the recommendation. This changes factory prompt prose only, no runnable code and no behavior of any product the factory builds; pre-existing tests keep their assertions.

## Scope

- `commands/manage.md`, the **Triage** paragraph: replace the chore clause of the recommendation rule so a chore is recommended only when nothing the owner or a user sees changes (rendered output, copy, a message, owner-visible script output) and no pre-existing test assertion changes. Keep the bug clause (visible behavior wrong today, plain cause) and make the milestone clause say new visible behavior is a milestone however small. The Follow-ups paragraph's "the tag the Triage rule gives" and the Intake text that points at Triage stay as they are and inherit the rule.
- `agents/discovery.md`, the sentence that lists the recommended pipeline per item (`standalone bug`, `standalone chore`, `debug`, `milestone`, `docs`): state the same chore test, and that a small new visible behavior is `milestone`, never `standalone chore`. Say it once there, not per scanner. The CI-flake line under `## standalone` (a flake is `standalone chore`) stays: it changes nothing a user sees.
- `agents/retro.md`, `## Propose`, the sentence that pairs a lesson with a backlog item to fix existing instances: the item's tag follows the Triage rule in `commands/manage.md`; a fix for visible wrong behavior is `(standalone bug)`, not `(standalone chore)`.
- Searched for statements this makes untrue or that state the same rule (`agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, the question bot, `tests/`):
  - edited above: the three sites.
  - agree and stay unchanged: `agents/ticket.md` Write and `agents/spec-gate.md` item 13 (the source of the test); `pipelines/standalone.md` `## ticket` launch Types; `README.md` and `docs/guide.md` ("a chore that changes nothing you see"); the question bot's `/chore` intake and `commands/file.md` (the owner picks the kind by hand, no recommendation); `agents/discovery.md` CI-flake line.
  - No unit or acceptance test pins any of these statements (tests never assert prompt wording), so none depends on the change.

**Out of scope:** `agents/ticket.md`, `agents/spec-gate.md`, and `agents/review.md` (they already hold the test); the standalone pipeline's handling of an over-sized or needs-design item; retagging items already in a BACKLOG.md; a script that checks a tag against a ticket; tests of prompt wording.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `commands/manage.md` Triage recommends a chore only when nothing the owner or a user sees changes (rendered output, copy, a message, owner-visible script output) and no pre-existing test assertion changes; it recommends milestone for any new visible behavior however small, and a bug for visible behavior wrong today with a plain cause. Review reads it against `agents/ticket.md` Write and finds no case the two classify differently.
- [ ] `agents/discovery.md` states the same chore test where it lists the recommended pipelines, and says a small new visible behavior is `milestone`, never `standalone chore`. Review reads each of the three occurrences from the issue (visible scroll fix, copy pass, new wake lock) against it and finds none recommended as a chore.
- [ ] `agents/retro.md` Propose says a backlog item paired with a lesson is tagged by the Triage rule, and a fix for visible wrong behavior is `(standalone bug)`.
- [ ] No other prompt, doc, or README statement of the chore test disagrees with the three edited sites.
- [ ] Pre-existing tests keep their assertions; `commands.unit` and `commands.lint` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-29 (review, text)

Findings: agents/discovery.md:83 still says `milestone` for one that adds behavior or needs a design, which disagrees with the narrowed Triage rule (criterion 4).

### Required fixes

- [x] agents/discovery.md:83 - (text) replace "  rules (manage.md Backlog intake); `milestone` for one that adds behavior or needs a design. When" with "  rules (manage.md Backlog intake); `milestone` for one that adds visible behavior, however small, or needs a design. When"
