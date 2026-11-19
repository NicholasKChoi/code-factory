# ENG-107 review 2

Verdict: APPROVE. Tip 25c75dcc, base origin/main. Docs ticket, low risk.

## Blocking findings
None.

## Acceptance criteria
- Lean option on `manage next|run|drive` and `drive-loop.sh`, what it restricts and defers: pass. Checked against manage.md `## Lean` (lines 802-827), manage.md argument-hint and line 15, and the drive-loop.sh header (`--lean` runs `drive once lean`).
- `pick: wait` ends the loop before the pass with no claude session: pass. Matches the drive-loop.sh header and its wait branch (line 191), and the next.sh header for `wait`. The "until one changes nothing" sentence is followed at once by the `pick: wait` sentence.
- Every added statement true: pass. I checked each against the sources. The risk and model restriction, never lowering a model, the deferrals (milestone, RCA, `(debug)`, `standard` and `high`), Deferred (lean), and drained as terminal all match. The "Answering questions from Discord" pointer matches the heading at guide.md:266. The implementer's report cites a source for each claim.
- Only docs/guide.md changed: pass (`git diff --stat` shows 1 file).
- Invariants: "Rules agree across agents" holds, since the guide matches manage.md.

## Notes
- No bot, lint, or UI checks apply to this docs-only diff. commands.lint does not cover docs and was not run.
- I did not check the exact diff of the "Spend where the risk is" bullet's pointer beyond the heading exists. It is accurate.
- Non-blocking: with `--from-answer` the debounce wait still precedes the `pick: wait` exit, so "costs nothing" means no model cost. That is accurate as written.

## Coverage
Reviewed docs/guide.md diff, manage.md Lean, drive-loop.sh and next.sh headers.
