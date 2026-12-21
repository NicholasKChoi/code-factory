# Tech-lead: batch ENG-252-ENG-252

## Decision

NEEDS_SPEC. No PRs opened, nothing pushed. No blockers. One untested hotspot: `merge.sh open` decides
a PR is not open only from TASK-GRAPH.md rows, so a PR whose integrated row was archived to
ARCHIVE.md (`scripts/graph.sh archive`) is listed as an open decline forever. No test pins that case.

## Reviewed

- Batch: ENG-252, branch `eng-252-merge-qualify-open-automerge-py`, tip 724780bb3f8a1505700704f7641df6bd69747954, new (no PR).
- Range: `3ddccee5...724780bb` (merge base with origin/main to tip), 5 commits.
- Files: `scripts/automerge.py` (+261, new), `scripts/merge.sh` (+61/-26), `scripts/declines.py` (+15,
  `decline_lines` shared by `merge.sh decline` and `qualify`), `commands/manage.md` (Auto-merge
  rewrite, Stale PR body bullet), `docs/guide.md` (PR row), `tests/acceptance/test_automerge.py` (+477).
  Total +897/-163; about 360 lines of hand-written script logic, not counting tests.
- Ran `test_automerge.py` (20 OK) and `test_merge.py` (33 OK) in the scratch.
- Smoke-ran `automerge.settings`/`read_state` (read-only) against the real engine state: `('high', True)`.
  It parses REPO.md's commented `requireChecks: true   # ...` line correctly.
- Smoke-ran `automerge.py open` (read-only, makes no gh call) against the real engine state: it printed
  25 lines. Most are PRs merged long ago (#97, #135, #136, #137, #143, ...) whose rows now live in
  ARCHIVE.md as `integrated`. For example, ARCHIVE.md has ENG-050 with pr 97 and status integrated.
  Recent run logs' Final summaries do not list #97, so today's manager already leaves archived PRs out.
- Main moved to 6c0bbb62 (2 commits, including manage.md edits). `git merge-tree --write-tree origin/main <tip>`
  merges cleanly: no conflicts.

## Risk summary

- Invariant "Merging stays gated": holds. `qualify` and `open` only read and print. Neither calls
  `gh pr ready` or `gh pr merge` (a test checks this), and `merge.sh run` is unchanged.
- Invariant "Rules agree across agents": the Auto-merge rewrite keeps the labels other sections cite
  (Head pin, Decline line, Failed merge, repeat rule, the checks/`stack`/`stale-body` conditions, "its conditions").
  The callers (Batch gate step 5, babysit On GREEN, Open-PR pass step 3) still describe the old evidence flow until ENG-256 lands. See the notes.
- Irreversibility, concurrency, security: nothing new. No state format change and no migration needed.
- Merge risk, if it were opened: high. This is the code that decides whether Auto-merge runs.

## Untested hotspot

- `scripts/automerge.py:251-254` (`open_declines`): `merged` is built only from `state.graph` rows,
  which come from TASK-GRAPH.md. `scripts/graph.sh archive` moves retired integrated rows to
  ARCHIVE.md, and the run logs keep those PRs' decline lines. So every archived PR with an old decline
  is printed as `open #<n> ...`. ENG-256 (spec_ready, depends on ENG-252) wires `merge.sh open` into
  Final summary Needs you. Once it lands, Needs you lists about 20 stale declines on this project.
  There is no production caller at this merge. `OpenTest` has no ARCHIVE.md case.

## Non-blocking notes

- A failed `gh pr view` for the merge risk now gives class `risk` (`merge risk unreadable`). `risk` is a
  headed final class, so `next.sh` does not retry it until the head moves. The old prose classed a
  failed PR view as `no-head`, which is retried. This is what the ticket and the design's Behavior
  rules specify, and it fails safe (no merge). A transient gh outage can still park a PR until a push or
  a human, and in a drive pass it may file a handoff.
- `automerge.py:140` runs `stale-body.sh check` with no subprocess timeout. The `gh` read in
  `merge_risk` has a 120 s timeout. Only the manager's Bash timeout bounds a hang in this call.
- Until ENG-256 lands, babysit On GREEN (manage.md "log its decline under the Decline line class for
  that exit") and Open-PR pass step 3 still read as if the manager logs a checks decline itself. Auto-merge
  now says to decide every PR with one `qualify` call. The repeat rule keeps a double path from
  duplicating lines. ENG-256 owns that prose.
- `scripts/declines.py` gained `decline_lines` (the simplify trim). The ticket said declines.py is not
  changed. This is a pure extraction, and `test_merge.py`'s decline cases pass unedited.

## Spec gaps

- ENG-252 - scripts/automerge.py:251-254 - `merge.sh open` treats a PR as not open only when a TASK-GRAPH.md row with that pr is integrated, so an integrated row that `graph.sh archive` moved to ARCHIVE.md is not read and the PR's old decline line is listed as open (25 lines on the real engine state, most of them archived merged PRs such as #97) - add an OpenTest case in tests/acceptance/test_automerge.py: TASK-GRAPH.md without the row, ARCHIVE.md beside it holding `| ENG-4 | ... | integrated | ... | 14 | ... |`, a run log with `09:01 needs-you: #14 not auto-merged: risk z`; expected: `merge.sh open` exits 0 and prints no `open #14` line; it catches an `open` that reads only TASK-GRAPH.md rows (Scope and the Final summary rule should state that an archived integrated row counts as the task row)

## Verdict
verdict: NEEDS_SPEC
