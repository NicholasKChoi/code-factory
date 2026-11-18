# Tech-lead: batch ENG-084-ENG-086

Decision: **APPROVE - 4 draft PRs opened** (no blockers, no untested hotspots)

## Opened PRs (all new, base main; standalone, independent)

### ENG-084 - https://github.com/NicholasKChoi/code-factory/pull/134 - base main - new - head 5379a2f65ea0e31ee3b563f1c8db0cc877e660c2

## Merge risk
**low** - prompt and template-comment text only; a revert fully undoes it, and it touches no REPO.md field, state format, script, or `criticalPaths` symbol.

## Review focus
No hotspots: prose added to the designer's rule list and checklist plus one clause each in the planner and the template comment; no script, state format, or gate verdict changes.

### ENG-087 - https://github.com/NicholasKChoi/code-factory/pull/135 - base main - new - head be232d7104589c1a286dc41bc797352baf8752f8

## Merge risk
**low** - gate-responsibility prose only; a revert fully undoes it, no verdict word, REPO.md field, state format, script, or `criticalPaths` symbol changes.

## Review focus
No hotspots: the change moves who authors and first runs a named spec; acceptance-test still runs every added spec before merge, so a mistake here costs a gate cycle, not a merged defect.

### ENG-089 - https://github.com/NicholasKChoi/code-factory/pull/136 - base main - new - head 369b56160cc0edd815ef9327642ffc03eff91428

## Merge risk
**low** - one gate's blocking rule, prose only; a revert fully undoes it, and no verdict word, script, state format, or `criticalPaths` symbol changes.

## Review focus
No hotspots: prose narrowing one flag's evidence bar; the verdict words and the push and no-push paths are unchanged.

### ENG-086 - https://github.com/NicholasKChoi/code-factory/pull/137 - base main - new - head a0d25b2b5712f7ce0e46eb53d4a220bc06fc92dd

## Merge risk
**medium** - adds a run-log line kind that the manager's open rule reads and that blocks Auto-merge; backward-compatible (existing stale-body files and lines are read as before) and a revert undoes it.

## Review focus
- [`commands/manage.md:1248-1267`](https://github.com/NicholasKChoi/code-factory/pull/137/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264R1248-R1267) - if the deleted-file sweep closed an `unsaved` line as `deleted by owner`, or the open rule keyed it to a file name, Auto-merge would merge a PR whose body still describes an older head - check the sweep skip, the `unsaved` record key in the open and once-per-file rules, and the closing triggers agree - pinned by [`tests/acceptance/test_manage_next_calls.py`: test_manage_holds_every_required_call_and_rule_in_its_section](https://github.com/NicholasKChoi/code-factory/pull/137/files#diff-c2411adce7e8b5dd99c68fe17748172caeefb9988d03de6c809b1a3cb0e52a70R29-R38)

## ENG-086 / ENG-089 overlap in agents/tech-lead.md

Different sections (ENG-089: "Flag only these" and "Blockers found"; ENG-086: step 3 of opening the drafts). `git merge-tree --write-tree` merges every pair of the four branches cleanly (CHANGELOG.md has `merge=union` in .gitattributes, so the four `## Unreleased` entries union). No semantic conflict: ENG-089 changes no text that ENG-086's acceptance rows (TECH_LEAD_REQUIRED, section "No blockers or untested hotspots") read. Stated in both PR bodies (#136, #137), each pointing at the other.

## What I reviewed

- Base origin/main 1d2460b872553af1fedc81dca956c41e92dcb9bb; each branch's merge-base is that commit (no stacking).
- ENG-084 origin/main..5379a2f (2 commits): agents/designer.md, agents/planner.md, templates/DESIGN.md (comment only), CHANGELOG.md; +19/-3 (reviewable +16/-3).
- ENG-087 origin/main..be232d7 (3 commits): agents/implementer.md, agents/acceptance-test.md, agents/review.md, commands/manage.md, references/common.md, CHANGELOG.md; +49/-21 (reviewable +43/-21).
- ENG-089 origin/main..369b561 (1 commit): agents/tech-lead.md, CHANGELOG.md; +16/-1 (reviewable +13/-1).
- ENG-086 origin/main..a0d25b2 (2 commits): agents/tech-lead.md, commands/manage.md, tests/acceptance/test_manage_next_calls.py, CHANGELOG.md; +86/-15 (reviewable +35/-13).
- Checked: INVARIANTS (rules agree across agents: grepped agents/commands/pipelines/references/docs for the acceptance-ownership and tech-lead blocking statements, no stale contradiction found; merging stays gated: ENG-086 only adds an Auto-merge block, ENG-089 keeps the gate; state upgrades: DESIGN.md change is comment text, no field, no migration needed). `next.sh report pr-<n> stale-body` is a valid call (agent form `[a-z][a-z-]*`) and `scripts/allow.sh` already allows `bash $scripts/next.sh *`. No `criticalPaths` touched. Project Open questions: none. Issue lines: each issue (#40, #73, #68, #76) is named by exactly one ticket, so each PR carries `Fixes`.
- Gate reports read: ENG-084-review-4, ENG-087-review-8, ENG-089-review-6, ENG-086-review-10 (all APPROVE), ENG-086-acceptance-test-11 (PASS), batch-ENG-084-ENG-086-suite-2.

## Non-blocking notes

- Suite ran with 21 bot tests skipped locally (no discord.py); none of the four touches bot/. CI will run them.
- ENG-086's acceptance rows are text-presence pins on prose; they catch removal or relocation of the unsaved-line rules, not a reworded rule that changes meaning.
- ENG-089 lowers the evidence bar's reach: a real correctness bug whose producer tech-lead fails to cite becomes a note, and `autoMerge.maxMergeRisk: high` means such a PR can still auto-merge. This is the ticket's intended trade-off (issue #68), not a blocker.
