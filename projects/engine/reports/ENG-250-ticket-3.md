# ENG-250 ticket report (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-250-batch-py-batch-gate-step-1.md

## Summary

ENG-250, "Add scripts/batch.py to decide Batch gate step 1", component scripts, M6, risk high, about 350 business-logic lines (up from 320 for the hand-off check), depends on ENG-246. I re-specced it against the four gaps in `reports/ENG-250-spec-gate-2.md`:

1. **Skip vs base-only.** A skipped candidate that is also a base-only dependency of an update now prints both lines: `skip` at its own bottom-up position, and `base-only` once, before the first update that needs it. This matches the base prose in manage.md: the task is set `in_review` and then serves as a base-only branch. The design sample holds as written when its bottom task is `in_review`, since that task is not a candidate. Criterion 71 (respec 1) asserts both variants line by line, `in_review` and `tested`.
2. **Same-head dependency above a batch member.** This case now gives `leave <id> dep-open <dep>`, and the reasons are checked in a fixed order. I picked `dep-open` because it fits the design's existing reason list, so no new reason name is needed. Criterion 72 (respec 1) adds the test row spec-gate proposed: a new member, a same-head task above it, and an update above that.
3. **Prose-only hand-offs.** `members` gains `--synced <id>`. Every sync id must be named by `--synced` or `--stopped`, except a line skipped because one of its dependencies is stopped. If not, `members` exits 2 before printing anything. It also exits 2 for an id named by both flags, an id that is not a sync id, and a `--synced` id whose dependency is `--stopped`. New criterion (respec 1) covers this with a test. The manage.md step 1 bullet now states how to pass both flags and what a `members` exit 2 means. Scope lists what stays prose for tech-lead's Review focus: calling `order` before the syncs and `members` after them, re-reading the checkpoint after `order`, and an honest own-commit check result.
4. **Mechanical (manage.md sites).** Scope now names the Mode `run` step 5 sentence (to be reworded to point at `batch.py members`), the Checkouts tech-lead row, and Risk and model choice. It also names each step 2 to 4 sentence that refers to step 1, base-only branches, or the replay guard, and the three `agents/tech-lead.md` statements, including the description line and the one about batching new tasks. These come from a search of `agents`, `commands`, `pipelines`, `references`, `docs`, `README.md`, `tests` and `scripts` at `origin/main`.

Also folded in from spec-gate's Notes: `Scratch.stub_gh` records no arguments, so Tests now says a test-local `gh` stub is needed that answers per PR number and records its arguments.

Header changes: the On merge line adds `batch.py members --synced` to CONTEXT.md Key surfaces, because the design CLI shows only `--stopped` and no other ticket uses the new flag. I also appended a Re-spec 1 section.

## Diagrams

The flowchart from before stays. It now shows the synced and stopped ids going into `members`, and a `members` exit 2 stopping the gate.

## Open questions

none

## Overlap

`ticket-lint` printed no errors. It printed `sibling-overlap` warnings against ENG-247 to ENG-255 and two `review-only` warnings, on criteria 76 and 77. The warnings stand for these reasons:
- **ENG-247.** The overlap is on the hub file `commands/manage.md` and on `agents/tech-lead.md`. ENG-247 rewrites steps 2 to 4; this ticket edits only the step 1 sentences listed in Scope.
- **ENG-248 and later.** These overlaps are other sections of `commands/manage.md`, shared tests, or files only cited as exemplars or as unchanged (`scripts/declines.py`, `scripts/next.py`, `test_lock.py`, `batch-risk.sh`, `templates/REPO.md`). The ticket says edits to the hub file take no dependsOn.
- **ENG-251.** As spec-gate noted, ENG-251 also edits the Recorded PR head paragraph, so expect a textual conflict there at integration.
- **review-only.** Criteria 76 and 77 are on prose (`manage.md` and docs), so a reviewer reading them is the right check.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-250-batch-py-batch-gate-step-1.md
risk: high
questions: 0
