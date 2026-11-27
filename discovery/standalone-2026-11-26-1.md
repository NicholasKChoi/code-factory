# Discovery: standalone, 2026-11-26

Window: after sha f5da09a (HEAD 7bfd708). Watermarks in: ci=45746689579, issue=209, alerts=none.

## Checked
- CI on main: 30 most recent runs all success; none new failing. ci watermark = newest run id 45769594773.
- Issues: `discovery.sh uncovered` exit 0, listed 215-220 (all open, none covered). All six are real work; none is a question or duplicate. maxItems 5 cut #220, so the issue watermark is 219.
- Dependencies: Dependabot alerts disabled (403); no manifest-level outdated check applicable (stdlib Python/bash). Skipped.
- New debt: not swept in detail (no TODO/FIXME lines examined beyond the issue scan); none reported.
- Lint drift: not run (cheap but changes since last SHA are prompt/script docs; skipped).

## Items

1. GitHub issue #215: implementer mutation record as one row per test item, built by new `scripts/mutation-items.sh`. Pipeline: standalone chore (adds a script, edits `agents/implementer.md` line 145 "one entry per break", `agents/review.md` Contract). Priority medium. Confidence standard (design choice: script heuristics; could be milestone). Evidence: `scripts/mutation-items.sh` absent; implementer.md still says "one entry per break"; issue cites 24 of 28 game-mvp reworks.
2. GitHub issue #216: `ticket-lint.py --spec` warning `review-only` for criteria proven only by review reading the diff, plus `agents/ticket.md` rule. Pipeline: standalone chore. Priority medium. Confidence standard. Evidence: ticket-lint.py has `code-search` (line 282) but no review-only rule; 11 re-specs cited.
3. GitHub issue #217: ticket and spec-gate treat a Chore whose Scope changes owner-visible behavior as a type mismatch. Pipeline: standalone chore (`agents/ticket.md`, `agents/spec-gate.md`). Priority medium. Confidence standard. Overlaps the BACKLOG milestone item "Review NEEDS_SPEC for a wrong ticket Type"; that one is the review-side board question, this is the ticket/spec-gate-side prevention, so not a match under the file-and-symbol rule.
4. GitHub issue #218: route state-dir-only docs items to a state commit instead of a ticket and PR. Pipeline: milestone (changes manage.md docs intake and `agents/docs.md` contract). Priority low. Confidence standard.
5. GitHub issue #219: run log named with seconds and created exclusively. Pipeline: standalone bug. Priority low. Confidence high. Evidence: `commands/manage.md:395` `run-$(date +%Y%m%d-%H%M).md`; `scripts/drive-loop.sh:141` `drive-$(date +%Y%m%d-%H%M).md`; both minute resolution, so same-minute passes collide.

## Cut by maxItems
- GitHub issue #220: scratch files per-agent subdirectory and no relative paths (`references/common.md` line 69; manage.md state commit). Pipeline standalone chore, Priority low, confidence standard. Returns next run.

## Watermarks
ci=45769594773 issue=219 alerts=none
