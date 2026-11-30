# ENG-195 review 15 (delta mode)

Reviewed `dbe2dc5..c941184`: one file, `templates/QUESTIONS.md`. This is a text-only rework of review 12.

## Required fix check

The Required fix of review 12 landed verbatim, rewrapped only. Each fact the old sentence stated survived:
- the handoff carries `retro: <milestone id>`;
- the manager keeps or clears it only by `retro-gather.sh handoff`;
- that call deletes it once every integration of the milestone is covered by the recorded retro.

The added clause says an answered item is routed and then deleted. The diff touches nothing else.

## Findings

No blocking findings. The non-blocking notes of review 12 stand.

## Verdict
verdict: APPROVE
tip: c941184793031cdb84e8d360cef2c15ebc7d0b3b
