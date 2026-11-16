# Discovery: standalone, 2026-11-15 (run 4)

Window: after sha 2ac0d1e (base now 4e8a59d), marks alerts=none ci=43774813077 issue=64.

## Checked
- CI on main: 30 runs listed; all after the ci watermark are success except 43815903271 (tip 4e8a59d), still in progress (empty conclusion). No failures, no flakes.
- Issues: open issues above 64: #66, #67, #68, #71, #73, #74, #75, #76, #77, #85, #86, #87. None is named in BACKLOG.md, any TASK-GRAPH row, or any ticket file (grep for the issue numbers). Titles and bodies of #66, #71, #85, #87 read in full; the others judged from title.
- Dependabot alerts: disabled (403). No package manifest, so no outdated check.
- New debt: no TODO/FIXME/HACK/XXX added in 2ac0d1e..origin/main (only a `mktemp` false match in push.sh).
- Lint drift: skipped; CI lint is green on the previous base and the in-progress run is the only new one.

## Items (strongest first; 5 of 12 unfiled issues, cap maxItems=5)

1. Stale next pick: a pending retro freezes open standalone and docs PRs (GitHub #71)
   - Evidence: issue #71, commands/manage.md `next` step 2 (~lines 610-629): `in_review`/`awaiting_merge` standalone and docs rows are not gate-eligible, so the pick falls through to `retro`, a terminal pick in a drive, and open PRs stop reconciling and auto-merging.
   - Pipeline: standalone bug, Priority standard. Confidence: standard (owner-authored with the exact lines; the fix shape in manage.md is a judgment).
   - Why: one due retro stalls every open non-milestone PR in an unattended drive.

2. checkout: stale `.git/worktrees` admin dirs make every fetch's auto-gc fail after the clone migration (GitHub #66)
   - Evidence: issue #66, WOTR run-20261115-1308 line 9: 44 stale dirs, read-only in the sandbox; proposal is detection in `checkout.sh clean` or migration 005 with a one-time prune hint, and `-c gc.auto=0` on fetches in scripts/checkout.sh.
   - Pipeline: standalone bug, Priority standard. Confidence: standard (evidence from a real run; where the fix goes is open).
   - Why: every fetch errors until the owner prunes by hand outside the sandbox.

3. Auto-upgrade state in drive passes: apply pending unattended migrations under the manager lock (GitHub #85)
   - Evidence: issue #85: today a drive stops with `blocked: state upgrade required` or nags every pass (manage.md version check); proposal has the manager run migrations as `/code-factory:upgrade` step 2 does, falling back on exit 3 `normal-shell:`.
   - Pipeline: standalone chore (touches migrations and state, so likely high risk), Priority standard. Confidence: standard (changes the owner-trust boundary for unattended state writes; owner may want to decide).
   - Why: a pending required migration idles the factory until the owner appears.

4. Allocate report paths with a script, not by hand (GitHub #76; repeat after #11)
   - Evidence: issue #76 title states it is a repeat; report-path "next free n" is hand-chosen in common.md Reports.
   - Pipeline: standalone chore, Priority low. Confidence: low (body not read).
   - Why: hand-numbered report paths collide or skip.

5. graph.sh: refuse status=rework without a new `## Rework` section in the ticket (GitHub #75)
   - Evidence: issue #75 title; scripts/graph.sh set path.
   - Pipeline: standalone chore, Priority low. Confidence: low (body not read; touches a fail-closed script with acceptance cases).
   - Why: a rework row without a rework brief sends the implementer in blind.

Also open and unfiled, not reported for cap: #87 (model escalation ladder, enhancement, owner-authored, likely milestone-sized or standalone chore standard), #86 (squash commit format for chore/docs PRs, standalone chore standard), #77, #74, #73, #68, #67 (prompt/lint tightening, standalone chore low to standard). The manager should intake them from GitHub directly.

## Watermarks
alerts=none ci=43815903271 issue=87
