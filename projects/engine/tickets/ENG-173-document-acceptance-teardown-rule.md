# ENG-173: Document the acceptance harness teardown rule in CLAUDE.md

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 8 (one CLAUDE.md bullet; no code)
- **Depends on**: ENG-170
- **On merge**: none
- **Source**: BACKLOG.md item "Document the acceptance harness teardown rule" (follow-up of ENG-170)

## Context

An acceptance test that starts a background process (a bot wrapper, a service) and only signals the pid it recorded can leave the process loop alive after its temp dir is deleted; ENG-170 fixed one such leak in `BotCase`. The rule that prevents the next one is written nowhere an implementer reads. `CLAUDE.md` is a `styleSources` file every implementer and reviewer loads, and it already holds the acceptance-test bullet ("Check a changed script ... `tests/acceptance/`"); `docs/guide.md` has no harness section, `tests/acceptance/` has no README, and `REPO.md` `acceptanceHarness` lives on the state branch, not in the code repo. CONTEXT.md does not list `CLAUDE.md` as authoritative for a contract.

## Scope

- `CLAUDE.md`: add one bullet next to the existing `tests/acceptance/` bullet. It states the rule: a test that starts a background process owns its teardown; the cleanup (registered with `addCleanup`, or the case's own `stop`) kills the process's whole process group (a wrapper's child can outlive a signal to the wrapper alone) and tolerates an already-gone group, then asserts the process is gone (for the bot, that its lock is free) so a survivor fails the test instead of leaking. It points at the two examples by name: `BotCase.stop` in `tests/acceptance/test_question_bot_stale.py` (end state from ENG-170; `ScratchCase` subclass for the question bot) and `ScratchCase` in `tests/acceptance/fixture.py` (the base class whose `addCleanup` removes the scratch dir, so any process still running in it is orphaned). The implementer reads both against the code at ENG-170's branch tip or its merge before writing, and states only what they do.
- Docs sweep: a grep of `CLAUDE.md`, `docs/guide.md`, and `README.md` for acceptance-test cleanup or process teardown found no text the bullet contradicts, so no other doc changes.

**Out of scope:** changing any test or script; a `REPO.md` or template change (`acceptanceHarness` text is unchanged); a new docs file; a lint or test that enforces the rule.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `CLAUDE.md` states that a test that starts a background process kills its whole process group in teardown and asserts the process is gone, and names `BotCase` in `tests/acceptance/test_question_bot_stale.py` and `ScratchCase` in `tests/acceptance/fixture.py`; review reads each claim against `BotCase.stop` and `ScratchCase` at the merged ENG-170 code and finds it true (a doc claim; no test can run it).
- [ ] The bullet says why a signal to the wrapper pid alone is not enough, and that the group kill tolerates a gone process; both claims match `BotCase.stop`.
- [ ] No code, test, script, or `REPO.md` change; `commands.lint` and `commands.acceptance` still pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
