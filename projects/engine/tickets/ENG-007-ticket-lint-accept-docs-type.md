# ENG-007: Make ticket-lint accept `Type: Docs`

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: ~5 (`scripts/ticket-lint.py`: the `TYPES` set and two message strings), plus a test and a CHANGELOG line
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #27; discovery/standalone-2026-11-14-1.md item 1

## Context

`templates/ticket.md` and `pipelines/docs.md` define `Type: Docs` (the docs agent writes such tickets), but `scripts/ticket-lint.py` rejects it, so a docs ticket cannot pass the lint that `agents/ticket.md` and `commands/manage.md` require.

### Cause

`scripts/ticket-lint.py`, constant `TYPES = {"Feature", "Bug", "Chore"}`, is the set `lint()` checks the `Type` field against; Docs was added to the template and pipeline without being added here. The `type` error and the legacy-type warning in `lint()` also spell out "Feature, Bug, or Chore". Reproduced at the base: a ticket copied from an existing one with `Type: Docs` prints `type: Type is 'Docs'; must be exactly Feature, Bug, or Chore`. Nothing caught it because no test runs the linter: `bot/tests` and `tests/acceptance` have no case over `ticket-lint.py`, and `commands.lint` only runs `py_compile`.

Same defect elsewhere: the other places that restate the type list are `templates/ticket.md` (already lists Docs) and `CHANGELOG.md` history (a past entry, not edited). The milestone checks in `lint()` branch on `Feature` and `Bug` only, so a Docs ticket gets no milestone rule; that is not this bug (see Out of scope).

## Scope

- `scripts/ticket-lint.py`: add Docs to `TYPES`, and make the `type` error message and the legacy-type warning name all four valid types (derive the text from `TYPES`, or write it by hand; the implementer chooses).
- A test that runs `scripts/ticket-lint.py` as a subprocess on a ticket, following the exemplar `bot/tests/test_board.py` (script run as a subprocess) or the `tests/acceptance` harness; the implementer picks the location and updates `commands.unit`/`acceptance` comments only if a count there goes stale.
- `CHANGELOG.md`: a line under `## Unreleased`.
- Docs: the grep for the type list (`Feature, Bug, or Chore`, `Feature | Bug | Chore`) in `scripts/`, `agents/`, `commands/`, `pipelines/`, `references/`, `docs/` finds only the two lint messages; no other doc needs a change.

**Out of scope:** a Docs-specific Milestone rule (the template says a Docs ticket is always `none`; the linter does not enforce it for Docs today); changing `LEGACY_TYPES`; any other lint rule.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A ticket that is otherwise valid with `Type: Docs` and Milestone `none` lints with no `type` error and exit 0. A test fails at the base, where the linter reports a `type` error for it.
- [ ] A `Type` outside the four valid types (for example a misspelling) still prints a `type` error and exits 1; a test covers it, so widening the check to accept anything fails it.
- [ ] The `type` error message and the legacy-type warning name every valid type, Docs included.
- [ ] `templates/ticket.md` still lints clean.
- [ ] `commands.lint` and `commands.unit` pass; the tests the change adds run under whichever of `commands.unit` or `commands.acceptance` covers their directory.
- [ ] No INVARIANTS.md regressions

## Open questions

none
