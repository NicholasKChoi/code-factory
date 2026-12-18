# Discovery report: standalone, 2026-12-17 (run 2)

Window: 1ecc272..1b9469d (origin/main).

## Checked
- CI on main: 15 latest runs after ci=50015987286 are all success. No item.
- Issues: `discovery.sh uncovered "$FACTORY_DIR" 322` exited 0 and printed 335 only.
- Dependencies: Dependabot alerts disabled (HTTP 403), skipped. No outdated check run (no package manifest in scope).
- New debt: no added TODO/FIXME/HACK/XXX lines in the window.
- Lint drift: skipped (a 1-issue, green-CI window; not run).

## Items

1. GitHub issue #335: review treats a traced prose defect as "not reproduced", so defects in the diff's own prompt lines ship as follow-up Bug tickets
   - Pipeline: standalone chore. Priority: normal. Confidence: standard.
   - Evidence: issue #335; edit is a prose rule in agents/review.md Bar after "A defect you reproduce". The issue cites ENG-236-review-10, ENG-239-review-8 note 2, ENG-226-review-12 (three follow-up Bugs, about $4.95 and 3 owner questions). The edit changes reviewer behavior only, no owner-visible output, but it could be read as a milestone-level behavior change, so standard.
   - Why: stops review from filing real prompt defects as non-blocking notes that cost a Bug ticket each.

## Watermarks
alerts=none ci=50229293316 issue=335
