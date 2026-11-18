# ENG-088 spec gate (report 2)

Read at origin/main (1d2460b). Ticket: tickets/ENG-088-simplify-must-run-skill.md.

## Verdict: NEEDS_SPEC

## Gaps

1. **Open questions (owner)** - The relaunch bound (once, or N) decides the main failure path of the new rule: what the manager does when the proof line is missing. Scope says "as the owner decides", so an implementer cannot write step 2 without guessing. Board question Q103 is already filed. Proposed fix: after the owner answers, write the number into Scope and delete the open question. Meanwhile "relaunch once, then Needs you" is a sane default if the owner wants to waive it.

2. **Scope, relaunch vs. the bottom-up rebase chain (not owner)** - Step 2 trims member by member and rebases each upper branch onto the new lower tip, and the manager records the new tips. The ticket says "relaunch simplify for the members lacking it" and does not say what happens to members above a relaunched member. If a lower member is relaunched and its trim commit changes its tip, the already-rebased upper members are no longer on that tip. A relaunch of a member that already has a trim commit also needs a rule: run /simplify again on top of it, or only prove it ran. An implementer would guess. Proposed fix: state the relaunch scope, for example "relaunch from the lowest member lacking the line through the top of the batch, with the same fork-point and rebase order, and the brief tells the agent that earlier trim commits stay". Also say whether tips already recorded are re-recorded or discarded when the bound is exhausted ("nothing is pushed" is stated; the recorded `branchTip` rule is not).

3. **Testable criteria (minor)** - The fallback proof "a line stating it ran and what it changed" is self-attestation: the agent that skipped the skill could write it. The criterion "report carries a line proving the skill ran" is therefore not observable as proof. Proposed fix: require the quoted skill output when the skill printed any, and for the no-output case require something checkable, such as the commit SHA of the trim, or "no changes" plus the skill name, and drop the word "proving" from criteria 2 and 3 in favor of "carries a line that quotes the skill's output or, when it printed none, names the commit it made or states that no change was made".

## Checks passed

- Grounded scope: manage.md Batch gate step 2 (lines ~1104-1137) exists; there is no agents/simplify.md. Quoted wording ("run `/simplify` in each task checkout", "Skip `low` risk tasks", skipped trim report line, "Record the new tips") matches the base.
- Other statements of the simplify brief or report contract: manage.md lines 169, 583 (Gate order table), 767, 1086-1103, 1204; agents/tech-lead.md:109; README.md:49; pipelines/docs.md:55. None restates the proof contract, and the criteria "grep and keep consistent" is a rule, not a stale list. Fine.
- Invariants: "Rules agree across agents" correctly named (Paths cover commands/**). No other invariant applies.
- Contracts, dependencies, size (~15 LOC), diagrams (none needed), On merge `none`, docs (CHANGELOG entry in Scope), input validation (n/a), no throwaway overlap in TASK-GRAPH, no migration needed (no REPO.md field or state format change).
- Risk standard: commands/manage.md is not in `criticalPaths`; correct.
- Unverified assumptions: lists that a subagent can invoke /simplify via the Skill tool and that the skill ends with quotable output. Adequate for the happy path.
- Search criterion: none over code. Criterion 6 uses `commands.lint`, which covers only scripts/py, so it cannot fail on the prose change; harmless, not a gap.

## Notes

- The "treat as failed" rule lives only in prose that no test can run; this is `standard`, so the untested-hotspot item does not apply.
- Criterion 1 depends on the implementer's report quoting prose; acceptable given the stated prose-only rationale.
