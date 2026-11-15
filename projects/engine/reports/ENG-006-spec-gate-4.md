# ENG-006 spec-gate report 4

Base: origin/main (f3db81b). Branch `eng-006-rewrite-checkout-statements` is not a ref in the main repo; I read the ticket and base files.

## Verdict: READY

## Gaps

none.

## Checked

- Gap 1 from spec-gate-3 is closed. Item 3 (init.md step 5), item 12 (agents/discovery.md, pipelines/discovery.md First runs, manage.md names-table discovery row), and the discovery criterion now make `PROJECT_DIR` optional for discovery: with none, the lint-drift check makes no `checkout.sh` call, is skipped, and the report says why. The manager's launch (Mode `discover` step 1) still passes it. The general criterion is reworded to "every launch that reaches a `checkout.sh` call passes `PROJECT_DIR`; a launch without one skips the call", which holds.
- Grounding at base: `commands/init.md` line 177 "## 5. First discovery" launches the `docs` and `standalone` scanners; `pipelines/discovery.md` line 55 has the "First runs" paragraph; `agents/discovery.md` line 69 has the Lint drift check ("detached worktree"). All named files and sections exist.
- The init-before-project premise is correct: init has no `PROJECT_DIR`, and `checkout.sh` derives the factory dir and slug from it, so skipping is the right behavior and needs no script change (out of scope stays consistent).
- Items 1 to 16, the earlier-verified points (rebase-up merge-base rule, item 16 test inputs with two rows, exit-2 wording, tech-lead batch name, grep criterion allowed-match list, existing-tests rule, invariants, risk high, On merge none, diagrams, unverified assumptions, diff-name-only criterion) are unchanged by re-spec 4 and still hold.
- Diagrams are unchanged and still accurate (the discovery-lint scratch is among the listed scratch names; skipping at first run does not alter the picture).

## Notes

- The diagram's scratch node lists `discovery-lint` without saying it is skipped on a first run; the prose covers it, so no change is needed.
- Item 16 pins the git command sequence, not the brief's text; review must confirm the brief matches the test order (criterion already requires it).
