# ENG-088: batch gate simplify agent must run /simplify and prove it

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (Paths match `commands/manage.md`; keep the simplify brief consistent wherever else it is stated)
- **Unverified assumptions**: a general-purpose subagent can invoke the `/simplify` skill (Skill tool) from a task checkout, and the skill ends with output the agent can quote; unit tests cannot exercise a live agent launch, so this is only observable in a real batch gate
- **LOC estimate**: 15 (prose in `commands/manage.md` Batch gate step 2)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #67; discovery report `.claude/code-factory/discovery/standalone-2026-11-17-5.md` (the launch prompt's `reports/discovery/` path does not exist)

## Context

Chore: no behavior the owner sees changes except that a batch gate whose simplify pass skipped the skill is now caught.

The change is prose only. `commands/manage.md` Batch gate step 2 launches one general-purpose agent (there is no `agents/simplify.md`) and its brief says "run `/simplify` in each task checkout". In a real run (issue evidence: SGS-157 batch gate) the agent reviewed the diff by hand and never invoked the skill. Nothing in the brief asks for proof, and step 2 says nothing about what the manager does with a report that lacks it, so the gate passed on findings that did not come from the skill. No unit test can run a prompt, hence the prose-only criterion below.

## Scope

- `commands/manage.md`, Batch gate step 2 (Simplify): the brief states that `/simplify` must be invoked through the Skill tool in each trimmed task checkout, and that reviewing the diff by hand is not a substitute. The brief requires the report to carry, per trimmed member, a line quoting the skill's own summary output (or, when the skill printed none, a line stating it ran and what it changed), and skipped-trim members keep their existing report line.
- Same step: state what the manager does when the report is missing that line for a trimmed member: treat the simplify pass as failed, not as a pass, and relaunch simplify for the members lacking it. State the relaunch bound as the owner decides (Open questions); past the bound the tasks stay `tested`, nothing is pushed, and the cause goes under Needs you (filed on the board when `questionBoard` is true), as step 2 already does for a failed rebase.
- A batch where every member is a skipped trim or `low` risk has no trimmed member, so the proof requirement does not apply and the gate does not fail for the missing line.
- Grep `commands/` and `references/` for any other statement of simplify's brief or report contract (examples: the Gate order summary, the line near "Record the new tips") and keep them consistent; name no new wording here.
- `CHANGELOG.md` `## Unreleased`: one entry. No `REPO.md` field or state format changes, so no migration.

**Out of scope:** adding an `agents/simplify.md`; changing what `/simplify` does; a script that parses the report; the rebase and fork-point rules in step 2.

## Diagrams

Single prompt-prose change in one component, not a new control loop; no diagram required.

## Acceptance criteria

- [ ] Prose-only fix (no script or code a test can run). Scenario: a batch of two trimmed `standard` members where the simplify report describes a hand review and has no `/simplify` proof line for the second member. The base prose (Batch gate step 2 at the base SHA, `commands/manage.md`) leaves the gate to continue to suite; the corrected prose must have the manager treat the pass as failed and relaunch simplify for that member (or, past the bound, leave it `tested` under Needs you). The implementer's report quotes the base step 2 prose (file and base SHA) and the changed prose; review treats a missing or non-discriminating record as a `test` finding.
- [ ] The step 2 brief requires invoking `/simplify` via the skill in each trimmed checkout and forbids a hand review in its place.
- [ ] The step 2 brief requires a per-trimmed-member report line proving the skill ran, and the manager rule names that a report lacking it fails the pass.
- [ ] A batch with no trimmed member (all skipped trims or `low` risk) is stated not to need the proof line.
- [ ] Every other doc statement of the simplify brief or report contract found by the grep agrees with step 2.
- [ ] `commands.lint` passes; no instruction in step 2 about the rebase, fork point, or skipped trims changes meaning.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: How many times does the manager relaunch simplify after a report missing the `/simplify` proof line before stopping the batch under Needs you: once, or another bound?
