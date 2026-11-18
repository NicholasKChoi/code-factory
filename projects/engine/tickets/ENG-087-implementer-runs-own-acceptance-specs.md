# ENG-087: Implementer runs and mutation-checks the acceptance specs its ticket makes it write

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (the same exception to "only acceptance-test runs acceptance tests" is stated in implementer, common.md Processes, acceptance-test, manage, and review); Merging stays gated (no gate step added or skipped); Plugin paths stay portable (prose added to agents and commands names plugin files by `${CLAUDE_PLUGIN_ROOT}` only)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (a few sentences in `agents/implementer.md`, `agents/acceptance-test.md`, `commands/manage.md`, and `references/common.md`; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #73; discovery report `.claude/code-factory/discovery/standalone-2026-11-17-5.md` (the path the launch prompt gave under `reports/discovery/` does not exist; the report is at this state-dir path)

## Context

Tickets often name an acceptance spec in a criterion, so the implementer writes one. Two rules then stop it checking its own work: `agents/implementer.md`, Unit tests, says "Do not author acceptance-harness tests ... a separate gate owns those", and `references/common.md`, Processes, says only acceptance-test runs `commands.acceptance` or browser and end-to-end tests (the one exception is a task that changes the harness itself). So the spec the implementer wrote is neither run, mutation-checked (the Unit tests rule, which ENG-081 already restated per row, case, and assertion), nor, on a Bug, run at the base. Acceptance-test runs after review, so review is the first gate to execute the spec and each defect costs a full rework (issue #73 cites six of eight implementation reworks in one window). Chore: prompt and reference text only; no behavior the owner sees changes.

## Scope

- `agents/implementer.md`, Unit tests: replace the sentence that forbids authoring acceptance-harness tests with a rule that the implementer writes an acceptance spec when a criterion of the ticket names one, and leaves all other acceptance coverage to acceptance-test. Keep the sentence about not writing tests that restate schema markers or generated code.
- `agents/implementer.md`, same section: the mutation rule and the Bug regression-at-base paragraph (scratch checkout `regress-<id>`) apply to an acceptance spec file the implementer added or edited, the same as to a unit test. (respec 1) How it runs one: `commands.acceptanceSetup` first when set, then the named spec file alone, with the harness's own single-file invocation derived from `commands.acceptance` and the nearest existing spec, under `timeout`; never the whole `commands.acceptance` suite. When no single-file invocation can be derived or the harness cannot be provisioned, that spec is a blocker (next bullet).
- `references/common.md`, Processes: restate the acceptance-test-only rule as "across the suite" and add the exception for spec files the implementer added or edited (setup, then run by file under `timeout`, mutation-checked, and on a Bug ticket run at the base), next to the existing harness-change exception. Keep that exception and the "review checks that record" statement.
- `agents/implementer.md` Report back: the "Mutation checks" and Bug-ticket lines cover acceptance specs, and the report says which spec files were run and by what command. An acceptance spec that cannot be run (no single-file invocation, or the harness cannot be provisioned) is reported as a blocker for that spec, never silently skipped.
- (respec 1) `agents/acceptance-test.md`, Load and Write: today Write says to cover "exactly" the public surface and each acceptance criterion observable through the boundary, and its Out of scope names only the implementer's pure-function unit tests, so it would write a second spec for a criterion the implementer already covered, or rewrite that spec. Add a rule: acceptance-test reads the spec files the diff already adds or edits, does not duplicate a criterion or surface one of them already covers, writes tests only for what they leave uncovered, and runs those existing specs as part of its Run (and judges whether they cover what they claim). Its post-review run, setup, and mutation rule for the tests it writes stay as they are.
- (respec 1) `commands/manage.md`, Acceptance-test skip rules: the never-skip paragraph's reason, that no other gate runs acceptance specs so a skipped one merges unverified, becomes untrue once the implementer runs its own spec files. Reword the reason to what still holds: the implementer runs only its own spec files, and the suite run belongs to acceptance-test, so skipping acceptance-test still leaves the suite unverified. The never-skip rule itself does not change.
- (respec 1) Read for consistency with the exception and fix any statement that contradicts it: `agents/review.md` ("Acceptance-test owns test authoring" and "Run no acceptance, browser, or end-to-end tests"), and `agents/implementer.md` Clean-before-handoff step 4 ("A pre-existing unit or acceptance test that fails"). Review itself still runs no tests; review may judge an implementer-run spec by reading the implementer's run and mutation record.
- `CHANGELOG.md` under `## Unreleased`: one entry. No `REPO.md` field or state format changes, so no migration.

**Out of scope:** the implementer running the full `commands.acceptance` suite; changing when acceptance-test runs or its skip rules; review running tests; any script change; a new `REPO.md` field for a single-file acceptance command.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/implementer.md` no longer forbids writing acceptance-harness tests; it says to write one when a ticket criterion names one.
- [ ] (respec 1) `agents/implementer.md` and `references/common.md` Processes state the same exception: acceptance spec files the implementer added or edited are run by file under `timeout` after `commands.acceptanceSetup` when set, using a single-file invocation derived from `commands.acceptance` and an existing spec, mutation-checked per row, claimed case, and assertion, and on a Bug ticket run at the base in a scratch checkout; acceptance-test covers the criteria those specs leave uncovered and reruns them with the touched component's existing specs (not the full suite), and the harness-change exception is kept. (rework 1)
- [ ] (respec 1) The implementer's Report back asks for the spec files run, the command, and the mutation and base-run records for them; a spec with no derivable single-file invocation or an unprovisionable harness is a blocker, not skipped.
- [ ] (respec 1) `agents/acceptance-test.md` says it reads the specs the diff already adds or edits, does not duplicate a criterion one of them already covers, and runs them in its Run; its post-review run and its Write coverage for criteria those specs leave uncovered are unchanged.
- [ ] (respec 1) Read each and confirm it agrees with the common.md exception: `commands/manage.md` Acceptance-test skip rules (no longer says no other gate runs acceptance specs; the never-skip rule is unchanged), `agents/review.md` test-authoring and "Run no acceptance ... tests" statements (review still runs no tests), `agents/acceptance-test.md` Checkout and Out of scope, and `agents/implementer.md` Clean-before-handoff.
- [ ] `CHANGELOG.md` has an `## Unreleased` entry describing the change.
- [ ] No text refers to a plugin file by absolute path; no script changed, so `bash -n` and `shellcheck` are unaffected.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: how acceptance-test splits coverage with an implementer-written spec, how the implementer runs one spec file (setup, invocation), and the stale manage.md reason "no other gate runs acceptance specs"; the consistency criterion had no concrete targets.
- Changed: Scope adds acceptance-test.md Load/Write, the manage.md skip-rule reason, and the single-file run rule; criterion 4 is now a read-each check over named sections; Invariants adds "Plugin paths stay portable".
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-17 (review, text)

Review ENG-087-review-6 bounced tip 7a7a94b5f22f7da9d0e7d482d0afb2d0425a2ba4. Findings (all text-only):

1. `references/common.md:134-135`: the exception says "added or edited because a criterion names it", narrower than `agents/implementer.md:77-78`.
2. `commands/manage.md:603-605`: "the suite run belongs to acceptance-test" contradicts `agents/acceptance-test.md:63` (full-suite runs out of scope).
3. `agents/acceptance-test.md:53`: Write still says "Cover exactly:", contradicting Load item 4.

Required fixes:
- [ ] (text) `references/common.md:134-135`: replace "An acceptance spec file the implementer added\n  or edited because a criterion names it:" with "An acceptance spec file the implementer added\n  or edited:".
- [ ] (text) `commands/manage.md:603-605`: replace "the implementer runs only\nits own spec files, and the suite run belongs to acceptance-test, so a skipped one leaves the suite\nunverified." with "the implementer runs only\nits own spec files, and acceptance-test covers the criteria they leave uncovered and reruns them\nwith the touched component's existing specs, so a skipped one leaves those unverified."
- [ ] (text) `agents/acceptance-test.md:53`: replace "Cover exactly:" with "Cover exactly, leaving out what the spec files in Load item 4 already cover:".
