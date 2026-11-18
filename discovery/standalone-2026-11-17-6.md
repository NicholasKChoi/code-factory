# Discovery report: standalone, 2026-11-17 (run 6)

Window: last run sha 7f40dca to origin/main tip 7f40dca (no new commits). Watermarks in: alerts=none ci=44227856115 issue=76.

## Checked
- CI on main: 30 runs listed; all `success`, newest is 44227856115 (already the watermark). No failures, no flakes.
- Issues: `discovery.sh uncovered $FACTORY_DIR 76` exited 0 and printed 77 and 87 (the two cut last run by maxItems). Both read with `gh issue view`.
- Dependencies: not rerun (no commits since last run; last run alerts=none).
- New debt: no commits in window, nothing to scan.
- Lint drift: skipped, no commits landed since 7f40dca.

## Items

1. GitHub issue #87: Escalate the model one rung per correctness bounce (sonnet -> opus -> fable) with an opt-in `models.escalationCeiling`
   - Evidence: issue #87 body; `commands/manage.md` Risk and model choice escalates one step only; `escalationCeiling` appears in no template, agent, or command.
   - Pipeline: `milestone` (new REPO.md field needs a design, migration, stateVersion bump, readers in agents/ and commands/; open decision on pinned overrides).
   - Priority: medium. Confidence: standard (adds behavior and a config field; owner opt-in cost question).
   - Why: a model that bounced twice currently gets the last try before a human-stop.

2. GitHub issue #77: ticket.md: search criteria are only for doc wording, for every kind of claim (follow-up to #18)
   - Evidence: issue #77 with two cited cases (SGS-151, SGS-153 re-specs); `agents/ticket.md` lines 101-104 scope the "never a search" rule to code the change removes only, so uniqueness/unreachability claims are not covered.
   - Pipeline: `standalone chore`. Priority: low. Confidence: low (issue itself says low; file only if owner wants fewer findings per round).
   - Why: spec-gate bounces tickets that prove uniqueness or unreachability by search.

## Not work
None.

## Watermarks
alerts=none
ci=44227856115
issue=87
