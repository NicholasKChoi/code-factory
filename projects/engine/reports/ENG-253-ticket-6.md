# ENG-253 ticket 6 (re-spec 2)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-253-backlog-py-match-tag-tally.md`

## Summary

ENG-253, "Add scripts/backlog.py (match, tag, tally) and call it from Backlog intake". Component `scripts`, M6, risk standard. LOC estimate goes from 230 to 235. Depends on ENG-246 (integrated). This re-spec folds in review 5's two spec gaps and its three test findings. The branch at `fd7fc647` mostly stands. The rework touches `tickets()` and the header's ticket-candidate text in `scripts/backlog.py`, `pipelines/discovery.md` step 2, the ticket-text list in `agents/discovery.md`, and the `test_backlog.py` cases below.

## Decisions

1. **The Out of scope paragraph is not compared.** A ticket's Scope text is cut before its `**Out of scope:**` paragraph, which is the same cut `scripts/ticket-lint.py` `scope_paths` makes. A Scope without that paragraph is compared whole.
   - Why: if a finding is wrongly matched to a ticket that excludes its file, the finding is dropped and lost. A missed match only files a duplicate, which the design Default accepts.
   - This narrows `design/M6.md`'s "title and `## Scope`". The ticket says so, but the design doc is not edited. A designer may want to add the same words there.
   - New criterion: a ticket that names a file only in Out of scope does not match a finding on that file (prints `file`). The same file named above the paragraph still matches.
2. **Discovery step 2 works with or without a `PROJECT_DIR`.**
   - With a `PROJECT_DIR`: step 2 calls `backlog.py match` and skips the item on a `match` line. On exit 2 it files the item and logs an `issue:` line, the same as manage.md.
   - With no `PROJECT_DIR` (init's First runs): step 2 compares each item against the BACKLOG.md bullets by hand under the rule in the `scripts/backlog.py` header, as `agents/discovery.md` already does. No project exists then, so there are no tickets or board items to compare. Step 2 appends as it goes, so two scanners returning the same item file it once.
   - Rejected: a `FACTORY_DIR` form of `match`. The design Contracts make `<PROJECT_DIR>` the first argument of every new CLI.
   - `commands/init.md` step 5 and the First runs paragraph defer to step 2, so they stay true and are not edited.
   - New review-checked criterion: an init scenario where both scanners return an item already in BACKLOG.md, and step 2 files neither and never calls the script with an empty path.
3. **The three test findings are folded into criteria** (all tagged `(respec 2)`):
   - Criterion 1: adds the same-file case where `name()` and a different symbol do not match. It fails if any two non-empty symbol sets count as shared.
   - Criterion 3: a run URL in a ticket's `Source` matches by run number. It fails if `Source` is not read for ids, or if the whole URL is used as the id.
   - Criterion 4: the queued-board case first checks through board `list` that one item is answered and one is queued.
   - Criterion 5: a missing BACKLOG.md exits 0 (the test fails if it exits 2). It also adds review's non-blocking note that stdout must be `file` when `questionBoard` is on and there is no QUESTIONS.md.

## Searches

- Every statement of the no-`PROJECT_DIR` discovery case: `references/common.md` (the discovery exception), `commands/init.md` step 5, the `pipelines/discovery.md` First runs paragraph, and `agents/discovery.md`. Only step 2 and `agents/discovery.md`'s ticket-text list change. The others defer to step 2 and stay true.
- Readers of the Out of scope marker in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md`: none restate the ticket match text. The template is unchanged.
- Tests: in `test_backlog.py`, only the branch's own cases are affected. No other test pins ticket Scope text.

## Diagrams

None. This is a single-component change outside the core control loop.

## Open questions

none

## Overlap

ticket-lint `--graph` printed no errors. It printed 17 `sibling-overlap` warnings. All of them were already there; this re-spec adds no new overlap. I am leaving them because:
- Most come from paths this ticket only names, not edits: `design/M6.md`, `scripts/declines.py`, `scripts/state.py`, `TASK-GRAPH.md`.
- ENG-249 and ENG-250 name `scripts/next.py` only as a reference. Neither edits it.
- ENG-254 and ENG-255 edit other functions of `scripts/run-pass.py`. This ticket replaces only the `TAG` constant and its one use in the backlog check.
- Adding a dependency would stall a branch that already exists, to guard against a conflict the rebase flow already handles.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-253-backlog-py-match-tag-tally.md
risk: standard
questions: 0
