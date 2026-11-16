# ENG-055: Skip the open-PR pass's Auto-merge step when maxMergeRisk is empty

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 15 (prose in commands/manage.md Open-PR pass, plus one CHANGELOG bullet)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md "Open-PR pass step 3 runs up to 5 minutes of ci-wait.sh even with maxMergeRisk empty" (found by ENG-049 review 2)

## Context

This change is prose only: no script, migration, or code a test can run changes. `commands/manage.md`
Auto-merge says that with `autoMerge.maxMergeRisk` empty "the factory never merges or un-drafts", and
Batch gate step 5 gates on "when `REPO.md` `autoMerge.maxMergeRisk` is set". The Open-PR pass (Mode:
`drive`) has no such gate: its step 3 runs `scripts/checks-evidence.sh` once per candidate (up to a
5-minute `ci-wait.sh` bound each, when `babysit` is true) and step 5 files a `needs-you: #<n> not
auto-merged` line per candidate, although nothing can merge. The pass was added by ENG-049 and copied
the "under the unchanged Auto-merge conditions" wording without the empty-`maxMergeRisk` gate. Prose
reviews and gates did not catch it because no test reads manage.md and the pass's own text never
mentions `maxMergeRisk`. The other Auto-merge callers are already gated: Batch gate step 5 by the
quoted clause, babysit GREEN by "merge the PR if it qualifies under Auto-merge".

## Scope

- `commands/manage.md`, Mode `drive`, `### Open-PR pass`: state that with `autoMerge.maxMergeRisk`
  empty the pass runs only the reconcile, the intake, and the end on milestone close. It does not
  run the Auto-merge step, does not call `checks-evidence.sh` or `ci-wait.sh`, and files no
  `needs-you: ... not auto-merged` line or handoff item, since nothing could ever qualify. Place the
  gate where a reader of the candidate list and steps 3 and 5 meets it, and keep the steps' numbering
  and the "with no candidate" and "with one or more" wording consistent with it.
- Other statements that become untrue or must agree: the Open-PR pass mentions elsewhere in
  `commands/manage.md` (the drive end text near "terminal `retro` with open-PR pass candidates", the
  stage table row for `retro`, and the Auto-merge section's caller list) and `pipelines/retro.md`
  (the sentence that the pass "auto-merges those that qualify"). Check each against the new rule and
  fix any that say the pass always checks or auto-merges candidates.
- `CHANGELOG.md`: a bullet under `## Unreleased`.

**Out of scope:** the Auto-merge conditions themselves; `scripts/checks-evidence.sh` and
`ci-wait.sh` (no change to the scripts); Batch gate step 5 and babysit (already gated); the pass's
reconcile and intake.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Prose-only bug. Scenario: a drive pass picks `retro`, `REPO.md` `autoMerge.maxMergeRisk` is
  empty, `requireChecks` is true, `babysit` is true, and one standalone row is `in_review`. The
  corrected Open-PR pass text produces: reconcile and intake run, `checks-evidence.sh` is not called
  (no wait on CI), no `needs-you: #<n> not auto-merged` line is logged, and the pass ends on milestone
  close. The base text, which reaches step 3 for that candidate and runs the script, does not. The
  implementer's report quotes the base prose (file and base SHA) and the changed prose.
- [ ] With `maxMergeRisk` set, the pass behaves as before: step 3 evidence, step 4 merge, and step 5
  Needs you for a candidate that does not qualify are unchanged.
- [ ] The new gate is stated in the Open-PR pass once, and every other statement of the pass's
  behavior in `commands/manage.md` and `pipelines/retro.md` agrees with it (none says the pass
  checks or auto-merges candidates unconditionally).
- [ ] `CHANGELOG.md` `## Unreleased` has a bullet for the change.
- [ ] `commands.lint` and `commands.unit` still pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
