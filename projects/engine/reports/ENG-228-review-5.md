# ENG-228 review 5

Tip reviewed: a25269517c78f67b7d8d2097261d0a48ac3ea457 (scratch from branch, base origin/main). Docs ticket, low risk, full review after Rework 1. The delta from d0022ac changes only docs/guide.md (a pure move of the section); manage.md is unchanged since review 3.

## Blocking findings

- docs/guide.md:474 - contract - The move put the "### Running the design conversation from your phone" section after "cited in the answer.", but more `##`-level body text follows it before the next `##` heading ("## Developing", line 577). The "`/code-factory:manage debug <bug>` investigates ..." paragraph (line 491), the "To keep a project moving ... `driveOnAnswer: true`" paragraph, the lean-drive text, and the `bot/fake.py` paragraph now sit under the Remote Control `###` heading. They are about debugging, drive loops, lean drives, and the fake bot, so a reader sees them as part of the Remote Control section. This is the same defect review 3 raised, moved down: the section is still in the middle of the text its heading now owns. Direction: move the whole section (heading through "once you release the lock.") to the end of "## Answering questions from Discord", i.e. just before "## Developing" and after the `bot/fake.py` paragraph, with the text unchanged. Then no existing paragraph falls under the new heading. (`grep -n '^#' docs/guide.md` shows the section 333-577 holds no other `###`, so the section's end is the line before `## Developing`.)

## Acceptance criteria

1. manage.md Mode `drive` names `/code-factory:manage <slug> milestone <id>` and Remote Control (lines 1335-1336). PASS (unchanged since review 3).
2. Handoffs paragraph files the terminal **design** handoff, naming the slug command, where to run it, and what waits on it; the existing sentence supplies the rest. PASS (see note 1).
3. guide.md Remote Control section with four steps and the lock note: content PASS, placement fails (blocking finding). Sources were local `claude --help` output; plan or login requirement and poll rendering are worded as not guaranteed. The `claude remote-control` subcommand and the "claude.ai/code" claim are unverified by me.
4. `designQuestions: chat` paragraph uses `manage <slug> milestone <id>` with the one-project slug note. PASS.
5. Remaining slugless mentions are the two the ticket allows (guide flow table, pipelines/milestone.md:4). PASS.
6. Command text matches in both files; no absolute plugin path. PASS.

## Invariants touched

Rules agree across agents: holds. Merging stays gated: not affected. Plugin paths stay portable: holds.

## Bot reconciliation

No reviewBot check relevant to a Markdown-only diff. Lint not run: `commands.lint` does not cover Markdown.

## Non-blocking notes

1. commands/manage.md:1395-1400: the design clause is followed by the old sentence "The item names the exact command and where to run it ..., what waits on it, and what proceeds without it", so the item's shape is stated twice. Not contradictory.
2. The inserted text leaves one very long line; cosmetic.

## Coverage

Full diff of commands/manage.md and docs/guide.md, delta d0022ac..tip, heading structure of docs/guide.md. No UI.

## Required fixes

- [ ] docs/guide.md:474 - Move the "### Running the design conversation from your phone" section (heading through "once you release the lock.") to just before "## Developing", after the `bot/fake.py` paragraph, so the debug, `driveOnAnswer`, lean-drive, and `bot/fake.py` paragraphs return under "Answering questions from Discord". Text unchanged.

## Verdict
verdict: REQUEST_CHANGES
tip: a25269517c78f67b7d8d2097261d0a48ac3ea457
text-only: no
