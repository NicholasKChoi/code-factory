# Discovery: standalone, 2026-11-16 run 2

Window: f774eafb..origin/main (15 commits). Watermarks in: alerts=none ci=43927585335 issue=99.

## Checked

- CI on main: last 30 runs all `success`; nothing failing, no flakes. ci=43968038735.
- Issues above 99: #113, #114, #115 (open, none in BACKLOG.md, TASK-GRAPH.md, or QUESTIONS.md; grep by title words and numbers found nothing). Older open issues are below the watermark.
- Dependabot: 403 "disabled for this repository"; skipped. No package manifest, so no outdated check.
- New debt: no TODO/FIXME/HACK/XXX added since the last SHA.
- Lint drift: skipped; no scratch checkout made. `bash -n scripts/*.sh` on the main checkout passes.

## Items

1. Standalone ticket stage: write tickets that edit the same file section one after another (GitHub #115). Pipeline: standalone chore. Priority: standard. Confidence: standard.
   Evidence: `pipelines/standalone.md` `## ticket` says `run` step 0 writes every tagged item "in parallel"; sibling tickets cannot see each other. Issue cites eight re-spec sections on four tickets in two waves (ENG-033, ENG-034, ENG-054, ENG-056). The issue carries a suggested diff. A judgment remains on the sequencing rule's cost (serial ticket writing is slower).
   Why: the parallel rule caused repeated re-specs and gate runs.

2. spec-gate and ticket: hold a high-risk ticket to tech-lead's untested-hotspot bar before it is built (GitHub #114). Pipeline: standalone chore. Priority: standard. Confidence: standard.
   Evidence: `agents/tech-lead.md` Untested hotspots returns NEEDS_SPEC without a test that fails if the logic breaks; spec-gate has no matching check. ENG-049 and ENG-051 each went through build, review, and suite before that return (ENG-049 Re-spec 3, Rework 3, 4; ENG-051 Re-spec 4).
   Why: moves a late, expensive bounce to the spec stage. The exact check wording is a judgment call.

3. needs_spec rows: decide re-spec or spec-gate from the latest reports, and fold pending gate gaps into an owner-answer re-spec (GitHub #113). Pipeline: standalone bug (touches `scripts/next.sh` `last()` and manage.md Owner answers); could be debug if the owner wants a repro. Priority: standard. Confidence: standard.
   Evidence: `scripts/next.sh` rule `last(id, "ticket") > last(id, "spec-gate")` misreads a row with two re-specs between gates (ENG-051: ticket report 7, spec-gate report 6, gate ran on an unchanged ticket); manage.md Owner answers re-specs with only the answers and drops pending gate gaps (ENG-051 spec-gate 2).
   Why: wasted re-spec and gate runs; `next.sh` is a criticalPaths-adjacent decision script. Risk may be high if next.sh changes.

## Watermarks

alerts=none
ci=43968038735
issue=115
