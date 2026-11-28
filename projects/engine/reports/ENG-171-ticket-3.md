# ENG-171 ticket report 3 (Re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-171-merge-pass-retries-open-prs.md
Mode: re-spec from reports/ENG-171-spec-gate-2.md (NEEDS_SPEC, six gaps plus notes). Read at origin/main 4cf94f4.

## Summary

"A merge pick retries open standalone PRs that qualify for Auto-merge": Bug, component scripts, Risk high,
standalone, Depends on none, On merge none, about 310 business-logic lines (up from 220). A new
`scripts/declines.py` holds the one decline-line parser plus the repeat rule and the fire rule, and both
`merge.sh decline` and `next.sh` import it. `next.sh` gains an unforced `merge` pick and a `then:` line.
`manage.md` gains a pick-only Mode `merge`. The criteria cover: the firing and non-firing tables, the reader
outcome table, ordering and `then:`, lean, the `merge.sh decline` head argument and repeat rule, convergence,
shared parsing, the drive-loop unforced pick, the Behind PRs guard tests, the prose scenario, stale
statements, and lint.

## Gaps folded in

1. **Final-class convergence (decided):** the repeat rule now compares the head for `risk`, `gate`, and
   `stale-body` only. A same-class decline given a head that is not the same commit as the carried head (or
   when the latest line carries none) prints a new line. The other classes stay class-only. Every Auto-merge
   caller passes the recorded `openPRs.<PR>.headSha` when one is recorded. A convergence criterion covers it:
   a decline at A, a recorded head B, `next.sh` picks `merge`, the decline at B prints, and after it is logged
   `next.sh` stops picking `merge`. Scope also accepts and states the cost: a retryable decline that never
   clears re-picks `merge` at every pass start. When `then:` is `wait` or `drained`, that is one unchanged
   session per loop start. Otherwise it is one Auto-merge consideration per such PR per pass.
   Additional fix the gate did not raise: placing `merge` before `continue` would have starved milestone work
   while a retryable decline stood, because every pass would pick `merge` and end unchanged. `next.sh` now
   prints `then: <pick>`, which is exactly the pick the same state gives with the rule off. Mode `merge` goes
   on with that pick in the same pass, without a second reconcile or intake. A criterion compares `then:`
   against a rerun with `maxMergeRisk` empty.
2. **Criterion 57:** replaced by script tests. The `merge.sh decline` repeat cases are in the decline
   criterion. A new `test_drive_loop.py` case shows that an unforced `merge` pick with an unchanged pass ends
   the loop after one pass with no "skipped" line. The claim about the manager's file changes is dropped.
3. **Reader outcomes:** a table for `maxMergeRisk`. Missing REPO.md, no block, no key, or an empty value
   leaves the rule off (exit 0). `low`, `medium`, or `high` (bare, quoted, or with a comment) turns it on. An
   unknown value exits 1 with the value on stderr. The value is read only when a candidate fires, so an
   unknown value with no firing candidate changes nothing. For `checkpoint.json`: a non-object `openPRs` or
   entry, or a bad `headSha`, means no recorded head, so a final decline does not fire and a retryable one
   still does. A `pr` cell that is not a positive integer is not a candidate.
4. **Behind PRs:** Mode `merge` always makes the batched `mergeStateStatus` read, whatever `lastBaseSha`
   says, so step 0.5 runs every `merge` pass with its selection unchanged. `UNKNOWN` is not rebased, and the
   0.4 rule is unchanged. `awaiting_merge` rows are retried through Auto-merge but never rebased. Mode
   `merge` adds no selection of its own. Instead of new selection code, the criterion names the existing
   `ForkTest` guard tests (`test_only_an_in_review_standalone_row_reading_dirty_or_behind_is_pushed`, the
   expected-tip, lease, already-on-base, and conflict tests). It also states that a missed `behind:` dedupe
   costs only a refused or conflicting call, which pushes nothing.
5. **Stale statements:** each site is named in Scope:
   - Auto-upgrade lock names.
   - Backlog intake placement, and its "one exception" sentence.
   - Lean Picks.
   - Mode `next` rules, `wait`, and the final "Otherwise: `run`" bullet.
   - Mode `drive` closing prose and Drained.
   - Open-PR pass lead.
   - Auto-merge "Three callers".
   - Fresh-session loop.
   - Mode `babysit` checks-pending paragraph.
   - `pipelines/retro.md` Intake paragraph.
   - `docs/guide.md` drive-loop and lean paragraphs.

   Two sites were checked and need no change: `argument-hint` stays as it is because `merge` is pick-only,
   and the guide's "Files behind the boxes" `PR` row already lists the scripts. `drive-loop.sh` is unchanged
   and its header stays true.
6. **Head parse:** the carried head is the hex after a final ` head ` at the end of the right-stripped line.
   Text inside the detail never counts. `merge.sh decline` rejects a detail that ends in ` head <hex>`
   (exit 2). A shared-parsing criterion runs one fixture table through both scripts, including a `gate` row
   whose detail ends `head moved from <a> to <b>` that fails a parser taking `<b>`.
   Notes: Scope states that the retryable re-pick cost is accepted, and that both callers put the absolute
   script dir on `sys.path` before `import declines`.

## Searches run (items 2, 11, 17)

- Tests: `tests/acceptance/test_next.py`, `test_merge.py`, `test_drive_loop.py`, `test_rebase.py`, and
  `test_allow_coverage.py`. The fixture writes REPO.md from the template (`maxMergeRisk: ""`), so every
  existing test keeps its values. No existing test pins the line count of the pick form.
- Docs and prompts: `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md`, searched
  for open-PR pass, Auto-merge, decline, repeat rule, `pick: wait`, drained, and lock names. Every hit that
  becomes untrue is listed in Scope. `agents/` and `references/` have none.

## Diagrams

A flowchart across components (declines.py, next.sh, merge.sh, the manager's Mode `merge`, rebase.sh, and the
state files), updated with the REPO.md read and the `then:` path.

## ticket-lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>`: no errors. One warning
stands: `review-only` on the Mode `merge` prose criterion. That criterion covers manager prompt text no test
can run. The decisions it depends on are tested elsewhere: `then:` in next.sh, and the push guards in
rebase.sh's named tests.

## Open questions

none

## Overlap

None found with open tickets.

No `## Proposed docs item`: the `Docs:` line names `docs/guide.md` Answering questions from Discord, which
exists at the base.
