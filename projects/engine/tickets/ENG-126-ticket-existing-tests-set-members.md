# ENG-126: Ticket author's existing-tests search covers tests that pin a whole set the change adds to

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/**`: the ticket agent's existing-tests search and spec-gate item 2's search must name the same triggers)
- **Unverified assumptions**: none
- **LOC estimate**: 12 (one bullet in `agents/ticket.md` Write, one sentence in `agents/spec-gate.md` Check item 2, one CHANGELOG entry; prose only)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #180

## Context

`agents/ticket.md` Write tells the author to search the tests for what the change alters, and every item it lists is a thing named by the change. A change that adds a member to a set (a key of an exported object, a method in an `Allow` list, a control in a row, an enum value) breaks tests that pin the whole set (`toEqual` on a list, `Record<keyof ...>`, a count), and those never name the new member, so the search misses them and the ticket's rule for existing tests contradicts the change. Spec-gate bounced three tickets of one milestone on exactly this. The change is prose only; behavior the owner sees does not change.

## Scope

Pre-existing tests keep their assertions (no code changes).

1. `agents/ticket.md` Write, the bullet that starts "Search the unit and acceptance tests for what the change alters": add that when the change adds a member to a set (examples: a key of an exported object, a method in an `Allow` list, a control in a row, an enum value, a list a response returns), the author also searches for the set's name and its siblings, and that a test pinning the whole set (examples: `toEqual` on a list, a `Record<keyof ...>`, a count, an ordered id list) depends on the change and so falls under the rule for existing tests that follows in the same bullet. Keep the rest of the bullet.
2. `agents/spec-gate.md` Check item 2, the sentence that lists what spec-gate searches the tests for: extend it with the same set-member case so spec-gate and the ticket agent search for the same things. State the trigger, not the replacement wording.
3. Doc check: grep `agents/`, `commands/`, `pipelines/`, and `references/` for other statements of the same search list (for example `agents/spec-gate.md`, `agents/review.md`, `templates/ticket.md`) and make each agree with the new trigger. Leave `agents/ticket.md` as the place that states the rule in full.
4. `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** the rule for existing tests itself (new expected value for a test of the changed behavior, pin the old setting for the rest); spec-gate's other items; scripts and tests.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/ticket.md` Write tells the author that adding a member to a set triggers a search for the set's name and siblings, and that a test pinning the whole set depends on the change and is covered by Scope's rule for existing tests. Prose only, so there is no test. Prose-only scenario: a ticket that adds a `PATCH` method to a route's `Allow` list while a unit test asserts the whole `Allow` header value; the base bullet gives no instruction to look for that test (the `Allow` header is not something the change names in the bullet's list), the changed bullet does.
- [ ] `agents/spec-gate.md` Check item 2 triggers its own test search on the same set-member case, and no agent, command, pipeline, or reference file states the search list in a way that contradicts it.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] Pre-existing tests keep their assertions and pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
