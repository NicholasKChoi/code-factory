# ENG-228 review 3

Tip reviewed: d0022ac4979544748cbeeff0f337a45e5e3db51a (scratch review-eng-228-remote-control-docs, base origin/main). Type Docs, risk low.

## Blocking findings

- docs/guide.md:455 - contract - The new `###` section "Running the design conversation from your phone" is inserted in the middle of the slash-command text. Its `### ` heading now owns the two paragraphs that follow it: "From a terminal session, `/code-factory:file ...`" (continues the slash-command paragraph above) and "Each thread name starts with the project's slug ..." (thread lifecycle and attachments). Both now read as part of a Remote Control section, which they are not. The ticket asks for the section near the slash-command paragraph, not inside the text. Direction: move the whole section (heading through "once you release the lock.") to after the paragraph ending "cited in the answer." (the last paragraph of "Answering questions from Discord"), so that no existing paragraph ends up under the new heading. Leave its text unchanged.

## Acceptance criteria

1. manage.md Mode `drive` names `/code-factory:manage <slug> milestone <id>` and the Remote Control route (manage.md:1335-1336); table rows 1344-1346 end in terminal: **design**. PASS.
2. Handoffs paragraph (manage.md:1395-1398) adds terminal phase **design** inside the `questionBoard` true rule, naming the full slug command, where to run it, and what waits on it; the existing sentence after it supplies the options and what proceeds without it. PASS (see note 1).
3. guide.md has the section with the four steps and the manager-lock note. PASS on content; the placement defect is the blocking finding. The docs report lists local sources only (`claude --help`, `claude remote-control --help`), and the plan or login requirement, poll rendering, and machine-must-stay-running claims are worded as not guaranteed or left out. I confirmed `--remote-control [name]` in local `claude --help`. I could not check the `claude remote-control` subcommand or the "or claude.ai/code" claim beyond the docs report, so those two are unverified.
4. `designQuestions: chat` paragraph (guide.md:350-356) uses `manage <slug> milestone <id>` and says the slug may be left out with one project. PASS.
5. Remaining slugless mentions: guide.md:260 (flow table, allowed by ticket) and pipelines/milestone.md:4 (allowed by ticket, does not describe the design handoff). PASS.
6. Both files use the same command text; no absolute plugin path added. PASS.

## Invariants touched

Rules agree across agents: holds (same command text in both files). Merging stays gated: not affected. Plugin paths stay portable: holds.

## Bot reconciliation

No `reviewBot` block was checked and none is relevant to a Markdown-only diff. Lint was not run: `commands.lint` covers scripts and Python, and the diff changes only Markdown.

## Non-blocking notes

1. manage.md:1395-1400: the added clause is followed by the old sentence "The item names the exact command and where to run it ..., what waits on it, and what proceeds without it", so the shape of the item is stated twice. It is not contradictory; folding the design specifics into that one sentence would satisfy "one statement" better.
2. manage.md:1395: the inserted text leaves the old sentence on a very long line; the wrap is cosmetic.

## Coverage

Reviewed the full diff of commands/manage.md and docs/guide.md, the Handoffs paragraph, the Mode `drive` lead-in, and grep of docs/commands/pipelines for the slugless form. No UI inspection (no UI).

## Required fixes

- [ ] docs/guide.md:455 - Move the "### Running the design conversation from your phone" section (heading through "once you release the lock.") to just after the paragraph ending "cited in the answer.", so the "From a terminal session, ..." and "Each thread name starts ..." paragraphs return under "Answering questions from Discord". Text unchanged.

## Verdict
verdict: REQUEST_CHANGES
tip: d0022ac4979544748cbeeff0f337a45e5e3db51a
text-only: no
