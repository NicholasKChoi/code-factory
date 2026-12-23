# Tech-lead report: batch ENG-287-ENG-287

Decision: no blockers, no untested hotspots. Draft PR opened.

## PR

- https://github.com/NicholasKChoi/code-factory/pull/394, base `main`, new, head f9cafbd7256edd628577ba4369123c9ed0680f72

### Merge risk
**medium** - the call line every agent uses to run toolchain commands changes name and interpreter (public surface), but it stays backward-compatible in behavior and a revert undoes it.

### Review focus
- `scripts/run-command.py:20-22` - setup and command must run in one bash so exported variables reach the command - pinned by `test_run_model.py` export-variable transition
- `scripts/run-command.py:56-59` - SIGPIPE and SIGXFSZ must be reset before exec - pinned by `test_run_model.py` SIGPIPE transition (141)

## Reviewed
`origin/main...eng-287-port-run-command`, 5 commits, 17 files, +311/-65. No remaining `run.sh` names in the prompt dirs, docs, scripts, or `bot/`. Invariants checked: none violated. Migrations are untouched.

## Notes
- The unverified assumption (real nvm shellSetup) is carried as a Preview check on the PR.

## Verdict

verdict: OPENED
pr: ENG-287 394 f9cafbd7256edd628577ba4369123c9ed0680f72 new
