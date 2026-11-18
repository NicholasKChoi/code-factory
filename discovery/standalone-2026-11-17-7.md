# Discovery: standalone, 2026-11-17 (run 7)

Window: 7f40dca..HEAD on main. Prior marks: alerts=none ci=44227856115 issue=87.

## Checked
- CI: last 30 main runs. All completed runs succeeded. The newest run (44239219245, 1d2460b) had no conclusion yet; not counted, ci watermark stops at 44238846382.
- Issues: `discovery.sh uncovered` exited 0 and printed only 132.
- Dependencies: Dependabot alerts are disabled for the repo (403); skipped. No outdated-check run (no package manifest dependencies checked).
- New debt: no added TODO/FIXME/HACK/XXX lines in the window.
- Lint drift: skipped (not run this pass; no new-since-SHA evidence sought).

## Items

1. GitHub issue #132: Drive: run discovery once per loop start, alongside ticket work, not as a pick that preempts it
   - Pipeline: milestone. Priority: medium. Confidence: standard.
   - Evidence: issue #132 body; `scripts/next.sh` rule 4 picks `discover` ahead of rule 5; `bot/run.py` `discovery_loop`; `scripts/drive-loop.sh`. It adds behavior and has open design points (locking, per-startup scheduling), so it needs a design.
   - Why it matters: a due scanner takes a whole drive pass, delaying ready tickets.

## Watermarks
alerts=none ci=44238846382 issue=132
