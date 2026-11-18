# standalone discovery 2026-11-17 (run 3)

Window: base 032f910..origin/main (3 commits: 7f40dca, 65c6639, c4a62cd). Marks in: alerts=none, ci=44152374384, issue=0.

## Checked

- CI: last 30 base-branch runs, none non-success. ci watermark unchanged.
- Issues: `discovery.sh uncovered .. 0` exited 0 and printed 16 numbers: 29 39 40 41 42 44 50 67 68 73 74 75 76 77 86 87. Read each. 5 reported (cap), 1 named as not work, 10 cut.
- Dependencies: Dependabot alerts disabled (403), skipped. Outdated check not run (no package manifest in this repo).
- New debt: no TODO/FIXME/HACK/XXX added in the window that names work was found by inspection of the 3 commits' subjects; not swept further.
- Lint drift: skipped (scope kept to issues this run).

## Not work

- #76 (allocate report paths by script): `scripts/next.sh <PROJECT_DIR> report <id> <agent> [count]` already computes the next free report number. The issue can be closed if manage.md uses it for launch prompts (not verified).

## Items

1. GitHub issue #75: graph.sh should refuse status=rework without a new `## Rework` section in the ticket. Pipeline: standalone chore, Priority medium, confidence standard. Evidence: issue body (six skips in two manager sessions); `scripts/graph.sh` has no check tying `rework` to the ticket. Why: a skipped section leaves reworkCount and the implementer's corrective-pass check without data. Judgment: whether a script guard or a manage.md wording fix is wanted.
2. GitHub issue #29: question bot has no command to re-run a drive pass after an external blocker is fixed. Pipeline: milestone (adds behavior, needs design), Priority medium, confidence standard. Evidence: issue body; `bot/slash.py` has no `/drive`. Why: a drained pass cannot be retried from a phone.
3. GitHub issue #39: add `/status [project]` slash command to the question bot. Pipeline: milestone, Priority low, confidence standard. Evidence: issue proposal; `bot/slash.py` has only `/bug`, `/chore`, `/docs`. Why: owner cannot see project state from Discord. Design alongside #29.
4. GitHub issue #74: ticket-lint should flag `Invariants: none` when a Scope path matches an INVARIANTS.md Paths glob. Pipeline: standalone chore, Priority medium, confidence standard. Evidence: issue body (SGS-144 Re-spec 3 cost a gate round); `scripts/ticket-lint.py` is the place. Why: avoids a spec-gate round per occurrence.
5. GitHub issue #87: escalate model one rung per correctness bounce (sonnet, opus, fable) with an opt-in ceiling. Pipeline: milestone, Priority low, confidence low. Evidence: issue body; manage.md Risk and model choice. Why: the same model gets the last try after two failures. Cost and model availability are an owner call.

## Cut by maxItems (come back next run)

40, 41, 42, 44, 50, 67, 68, 73, 77, 86 (76 is not work).

## Watermarks

alerts=none
ci=44152374384
issue=39
