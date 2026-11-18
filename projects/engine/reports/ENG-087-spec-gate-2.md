# ENG-087 spec-gate (report 2)

**Verdict: NEEDS_SPEC**

Read at origin/main. Scope files exist and the quoted text matches (implementer.md lines 64 and 76-88, common.md line 132, manage.md lines 599-604, review.md line 42).

## Gaps

1. **Scope / Acceptance, acceptance-test.md - no rule for an implementer-authored spec.** The ticket only says to check acceptance-test.md for "implementer never runs" statements. But acceptance-test.md Write says to cover "exactly" the public surface and "each acceptance criterion observable through that boundary", and its Out of scope says "pure-function unit tests (the implementer's)". Once the implementer writes the spec for a named criterion, acceptance-test would write a second spec for the same criterion, or rewrite the first. The implementer must guess how the two split. Proposed fix: add to Scope a rule in acceptance-test.md's Load/Write section. It reads the specs the diff already adds or edits, writes tests only for criteria and public surface those specs do not cover, and runs the existing ones as part of its run. Add an acceptance criterion: "acceptance-test.md says it does not duplicate a criterion an implementer-added spec already covers". Keep acceptance-test's post-review run unchanged.

2. **Scope, how the implementer runs a spec by file is unspecified.** `commands.acceptance` is the whole-suite command, and acceptance-test runs `commands.acceptanceSetup` first. The ticket says "run by file under `timeout`" and "harness cannot be provisioned" but not how to run one file, or whether the implementer runs `commands.acceptanceSetup`. An implementer would invent a command. Proposed fix: state that the implementer runs `commands.acceptanceSetup` if set, then runs the named file with the harness's own single-file invocation, derived from `commands.acceptance` and the nearest existing spec. If no single-file invocation can be derived, the spec is a blocker (the existing blocker rule).

3. **Acceptance criterion 4 (search criterion) is vague.** "No text still says the implementer never runs acceptance tests or that acceptance-test alone owns specs" has no concrete target, and the one known stale sentence is not named. `commands/manage.md` line 603 says "no other gate runs acceptance specs, so a skipped one merges unverified". After the change that is untrue, because the implementer now runs its own specs. Proposed fix: name that sentence in Scope and require it be reworded to "the implementer runs only its own spec files; the suite run belongs to acceptance-test, so a skipped one merges unverified against the suite". Reword the criterion to a doc-wording check: "manage.md Acceptance-test skip rules, review.md 'Run no acceptance... tests', and acceptance-test.md Checkout/Out of scope each agree with the common.md exception (read each)". Also note `review.md` line 12 ("Acceptance-test owns test authoring") and `implementer.md` Clean-before-handoff step 4 ("pre-existing unit or acceptance test") are adjacent and should be read for consistency.

## Notes

- Invariants field omits "Plugin paths stay portable", which a criterion already checks. Add it.
- Risk `standard` is right: no criticalPaths entry or strongModelTrigger touched.
- No script, migration, or REPO.md field change, so no migration needed. CHANGELOG entry is in Scope.
- Open questions: none. Dependencies: none. ENG-081 is integrated, so the per-row mutation wording exists at the base.
- No other open ticket in TASK-GRAPH rewrites the same prose (ENG-088 touches simplify only).
