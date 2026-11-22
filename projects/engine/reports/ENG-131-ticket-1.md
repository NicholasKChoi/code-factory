# ENG-131 ticket report

Verdict: written. File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-131-pass-context-check.md`

## Summary

ENG-131 "Add pass-context.sh and the manager's context-cap checkpoints" (Feature, M3, component scripts, risk high, priority high). About 120 lines of business logic: new `scripts/pass-context.sh` (~70), base-group allow rules for `pass-context.sh` and `drive-cost.py` in `scripts/allow.sh`, and the matching `commands/upgrade.md` and `commands/init.md` lists, the manage.md checkpoint rule, the `context cap` terminal condition and the run-log `cap:` line, and `pass-context.sh` in the `docs/guide.md` `LOOP` row. Depends on none. Covers M3.1 (the cap check and the manager's clean end). The criteria cover every C3 case: usage and invalid-cap exit 2, `off`, missing stream exit 1, `ok` and `over` at the design's boundary samples, last top-level event rather than the peak or a sub-agent event, the three-field sum, no event, unparseable lines (design question 2), the marker overwrite and a failed marker write. They also cover both allow rules, the existing `test_allow_coverage.py` passing on the new unprefixed call, the manage.md rule and terminal condition (checked by review, per the CLAUDE.md rule against tests of prompt wording), the docs lists, fixture env stripping, and the CHANGELOG. `ticket-lint.py --spec` ran clean, with no errors or warnings.

Adopted plan answers:
- Design question 1: one check before a Rebases step's first call, whether that is the script or the agent. There is none between `rebase.sh` and its conflict agent. Rebases that run inside a Batch gate's run-through (after the tech-lead push and in Auto-merge) are part of that unit and get no check, as the design's "never" row requires.
- Design question 2: a line that is not a JSON object is skipped.

Decision made in the ticket: when the cap is set and non-empty but invalid, the exit is 2 even if the stream variable is unset. C3's rows overlap for that input, and failing loudly on a caller bug is the safer choice.

## Diagrams

One Mermaid flowchart grouped into read, act, and record phases. It shows the manager's checkpoint in the drive pass, `pass-context.sh`, the stream, the `.cap` marker, the run log, and the Final summary end. It covers both triggers: a core control loop and crossing components.

## Open questions

None.

## Overlap

- ENG-123 (in_progress) touches the same lines in `scripts/allow.sh` (header), the same lists in `commands/upgrade.md` Permissions check and `commands/init.md` Permissions, manage.md Rebases (named by the Rebases checkpoint), the `docs/guide.md` flow table, and CHANGELOG.
- ENG-128 (in_progress) touches manage.md Mode `drive` Handoffs (next to Terminal conditions), `docs/guide.md`, and CHANGELOG.
- ENG-129 (in_progress) and ENG-130 (needs_spec) touch only CHANGELOG.

All of these are rebase-on-whichever-merges-first overlaps, stated in the ticket. None is a dependency.

## Notes for later M3 tickets

- B (drive-loop): this ticket already adds `CODE_FACTORY_DRIVE_STREAM` and `CODE_FACTORY_DRIVE_CONTEXT_CAP` to `tests/acceptance/fixture.py` `REMOVED_VARS`, because its own unset rows need them. B's ticket should drop that item. B also owns the `docs/guide.md` drive-loop paragraph about a pass ending at the cap.
- C (loop-start discovery): the design says to end on exit 3 "through the Final summary order", but a `manage discover` session is not run, drive, or babysit, so it has no run log or Final summary. C's ticket must say what a loop-start discover session does on exit 3. This ticket puts it out of scope.
- F (drive-cost): the `drive-cost.py` clause in `commands/upgrade.md` "what each missing rule costs" is F's to write, together with the retro call it names.
- The milestone Source names GitHub issue #153 (the cap and plugin-only issue). B should also cite it, so tech-lead's dependency rule puts `Fixes #153` on the PR of the last ticket in the chain.
