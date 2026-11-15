# ENG-006 spec-gate report 3

Base: origin/main (f3db81b). ENG-003 to ENG-005 are integrated, so I read `scripts/checkout.sh` (usage header) directly.

## Verdict: NEEDS_SPEC

## Gaps

1. Scope item 12 and the discovery criterion - discovery has a second launcher with no `PROJECT_DIR` - an implementer would guess - the re-spec passes `PROJECT_DIR` only from `pipelines/discovery.md` Mode `discover` step 1 (the manager). But `commands/init.md` step 5 ("First discovery") launches the `standalone` scanner (which holds the Lint drift check) through `pipelines/discovery.md` "First runs", and init runs before any project exists: `commands/init.md` has no `PROJECT_DIR`, and `checkout.sh` derives the factory dir and slug from it (`PROJECT_DIR/../..`, basename = slug). The new input list says `agents/discovery.md` takes `PROJECT_DIR` and its lint check calls `checkout.sh scratch "$PROJECT_DIR" discovery-lint`, so at init the scanner would call it with an unset or invented path. This also breaks the criterion "No agent or pipeline uses `"$PROJECT_DIR"` in a `checkout.sh` call without receiving it as an input". Proposed fix: state that `PROJECT_DIR` is optional for discovery. Scope item 12 and `agents/discovery.md` say that when the launch gives no `PROJECT_DIR` (init's first run; the First runs paragraph says so), the lint-drift check is skipped and the report says why. Add `commands/init.md` step 5 and the `pipelines/discovery.md` First runs paragraph to item 12 as the places that state "no `PROJECT_DIR` is passed". Reword the criterion to "every launch that reaches a `checkout.sh` call passes `PROJECT_DIR`; a launch without one skips the call". Marked `owner` only if the owner wants init's baseline to keep the lint check (it would need a project or a factory-level `PROJECT_DIR` form in `checkout.sh`, a script change that is out of scope); the default above needs no owner answer.

## Checked (no gap)

- Re-spec 3 rebase-up brief: `merge-base <lower> <upper>` in the upper checkout is the fork point before and after a `task` re-fetch of the lower branch (`checkout.sh task` force-fetches a non-`origin/` base on every call, per the usage header), so the rule is sound. Item 16 is a new test (its name is new, not quoted from code), with two rows and inputs only. The "implementer confirms row 2 fails with `rev-parse`" step is a real mutation that can fail.
- Tech-lead batch name `<first id>-<last id>` matches the existing simplify report naming and the `suite-<batch>`/`tech-lead-<batch>` design names.
- common.md `remove` exit-2 correction matches the header: `remove` deletes a task checkout, and refuses an untagged clone or a dir holding checkouts.
- Previously verified items (grounded line references, grep criterion allowed-match list, existing-tests rule, exit-5 handoff wording, invariants, risk `high`, On merge `none`, diagrams, unverified assumptions) are unchanged by re-spec 3; the base prompts still hold the quoted text (manage.md Worktrees at 417-447, Batch gate Simplify and Tech-lead bullets, discovery.md line 69 lint-drift sentence).
- Out-of-scope list and the diff-name-only criterion now include `tests/acceptance/test_checkout.py`; consistent. The criterion's "`commands.acceptance` pass" holds with the new test.

## Notes

- Item 16 pins the git command sequence, not the brief's text; if the brief drifts from the test, only review catches it. Acceptable for a prompt ticket; the criterion already requires the brief to state the same order.
- The names-table discovery row in `commands/manage.md` should say the scratch is project-owned by the manager's project and is skipped (no row use) when a first run passes no project.
