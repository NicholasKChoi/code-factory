# ENG-088: batch gate simplify agent must run /simplify and prove it

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (Paths match `commands/manage.md`; keep the simplify brief consistent wherever else it is stated)
- **Unverified assumptions**: a general-purpose subagent can invoke the `/simplify` skill (Skill tool) from a task checkout, and the skill ends with output the agent can quote; unit tests cannot exercise a live agent launch, so this is only observable in a real batch gate
- **LOC estimate**: 25 (prose in `commands/manage.md` Batch gate step 2)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #67; discovery report `.claude/code-factory/discovery/standalone-2026-11-17-5.md` (the launch prompt's `reports/discovery/` path does not exist)

## Context

Chore: no behavior the owner sees changes except that a batch gate whose simplify pass skipped the skill is now caught.

The change is prose only. `commands/manage.md` Batch gate step 2 launches one general-purpose agent (there is no `agents/simplify.md`) and its brief says "run `/simplify` in each task checkout". In a real run (issue evidence: SGS-157 batch gate) the agent reviewed the diff by hand and never invoked the skill. Nothing in the brief asks for proof, and step 2 says nothing about what the manager does with a report that lacks it, so the gate passed on findings that did not come from the skill. No unit test can run a prompt, hence the prose-only criterion below.

Step 2 trims bottom-up: after each member's trim it rebases the next member up onto the new tip (fork point recorded first), and the manager then records the new tips as each row's branch tip ("Record the new tips"; Recorded PR head notes the row's `branchTip` holds simplify's tips before any push). A relaunch can add a trim commit to a lower member, so every member above it must be rebased again in the same order. The relaunch bound follows the owner's answer to Q103: one relaunch, matching the Rules entry that reruns an agent once when its report is missing; when that relaunch also fails, the batch stops under Needs you.

## Scope

- `commands/manage.md`, Batch gate step 2 (Simplify), the brief: `/simplify` must be invoked through the Skill tool in each trimmed task checkout, and reviewing the diff by hand is not a substitute. (respec 1) The report carries, per trimmed member, a proof line: it quotes the skill's own output when the skill printed any; when the skill printed none, it names the trim commit SHA the run made on that branch, or states that no change was made and names the `/simplify` skill. Skipped-trim members keep their existing report line.
- (respec 1) Same step, the manager's check: a report missing the proof line for any trimmed member fails the simplify pass; it is not a pass, and suite does not run on it. A proof line that names a commit SHA is a claim that drives a state change, so the manager verifies the commit exists on that member's branch before accepting it (as the Rules entry on verifying agent claims does); a SHA that does not verify counts as a missing line.
- (respec 1) Same step, the relaunch: on a failed pass the manager relaunches simplify once per Batch gate and logs an `issue:`, as the Rules entry for a missing report does. The relaunch covers the members from the lowest trimmed member lacking the proof line through the top of the batch, with the same fork-point and rebase order as the first run; members below that one are not touched. In that range the brief names the members that run `/simplify` again (each trimmed member lacking the line) and tells the agent that earlier trim commits stay on their branches (it runs on top of them and reverts nothing); every other member in the range is only rebased onto the new tip below it. Skipped-trim members, `low` risk members, and base-only branches keep their existing step 2 rules in the relaunch. The relaunch writes its own report at a new `next.sh report` path, and the manager checks that report the same way.
- (respec 1) Same step, the stop: when the relaunch's report also lacks the proof line for any trimmed member it relaunched, the batch stops: every batch task stays `tested`, nothing is pushed, and the cause (naming each member without proof) goes under Needs you, filed on the board when `questionBoard` is true, as step 2 already does for a failed rebase. A relaunch that fails for another reason (a `checkout.sh fetch` exit, a rebase conflict) follows step 2's existing rules for that failure.
- (respec 1) Same step, recorded tips: after each simplify run (the first and the relaunch), on the failing path too, the manager records each member's tip as it stands, so every row's `branchTip` matches its checkout; the trim commits stay on the branches and nothing resets them.
- A batch where every member is a skipped trim or `low` risk has no trimmed member, so the proof requirement does not apply and the gate does not fail for the missing line.
- Grep `commands/`, `agents/`, `pipelines/`, `references/`, `README.md`, and `docs/guide.md` for any other statement of simplify's brief, report contract, or what follows a simplify report (examples: the Gate order table row, the line near "Record the new tips", Recorded PR head's note on `branchTip`) and keep them consistent; name no new wording here.
- `CHANGELOG.md` `## Unreleased`: one entry. No `REPO.md` field or state format changes, so no migration.

**Out of scope:** adding an `agents/simplify.md`; changing what `/simplify` does; a script that parses the report; the step 1 sync and the fork-point and rebase mechanics in step 2 (the relaunch reuses them unchanged); a second relaunch.

## Diagrams

Single prompt-prose change in one component, adding one bounded retry to an existing step rather than a new control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) Prose-only fix (no script or code a test can run). Scenario: a batch of three trimmed `standard` members (bottom to top A, B, C) where the simplify report quotes `/simplify` output for A and describes a hand review with no proof line for B and C. The base prose (Batch gate step 2 at the base SHA, `commands/manage.md`) lets the gate continue to suite; the corrected prose must have the manager fail the pass, relaunch simplify once over B and C only (A untouched, earlier trim commits kept, C rebased onto B's new tip), and, when the relaunch's report still lacks the line for B or C, stop the batch with every task `tested`, nothing pushed, and the cause under Needs you. The implementer's report quotes the base step 2 prose (file and base SHA) and the changed prose; review treats a missing or non-discriminating record as a `test` finding.
- [ ] The step 2 brief requires invoking `/simplify` via the skill in each trimmed checkout and forbids a hand review in its place.
- [ ] (respec 1) The step 2 brief requires, per trimmed member, a report line that quotes the skill's output or, when it printed none, names the commit it made or states that no change was made; the manager rule names that a report lacking that line for any trimmed member fails the pass, and that a named commit which does not verify on the member's branch counts as lacking it.
- [ ] (respec 1) Step 2 states the relaunch bound as one relaunch per Batch gate, and that a second failure stops the whole batch under Needs you (on the board when `questionBoard` is true) with every task `tested` and nothing pushed.
- [ ] (respec 1) Step 2 states the relaunch's range (lowest trimmed member lacking the line through the top of the batch), that members below it are untouched, that earlier trim commits stay, and that members in the range rebase in the same fork-point order as the first run.
- [ ] (respec 1) Step 2 states that tips are recorded after each simplify run, including on the stopped path, so each row's branch tip matches its checkout.
- [ ] A batch with no trimmed member (all skipped trims or `low` risk) is stated not to need the proof line.
- [ ] Every other doc statement of the simplify brief, report contract, or what follows a simplify report found by the grep agrees with step 2.
- [ ] `commands.lint` passes; no instruction in step 2 about the fork point, the rebase command, its abort and failure handling, or skipped trims changes meaning.
- [ ] No INVARIANTS.md regressions

## Open questions

None.

## Re-spec 1 - 2026-11-17

- Underspecified: the relaunch bound (owner question Q103), what a relaunch does to the bottom-up rebase chain and existing trim commits, what happens to recorded tips when the batch stops, and a proof line that the skipping agent could write unchecked.
- Changed: owner answer folded in (one relaunch, then stop the batch under Needs you); Scope and criteria now state the relaunch range, kept trims, recorded tips, and a checkable proof line (quoted output, a verified commit SHA, or "no change" naming the skill); the open question is removed.
- No branch work exists yet; nothing to keep or discard.
