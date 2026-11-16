# ENG-039 review 1

- Branch: eng-039-stale-body-head-and-pass-change, tip d10ead48f87cc01f546628a139da702332049c0f
- Base: origin/main (full review, risk high)
- Scratch: worktrees/review-eng-039-stale-body-head-and-pass-change (removed after this report)

## Verdict: NEEDS_SPEC

The code and prose have no blocking findings. The block is the ticket Type. This branch can be kept
as is. Once the ticket is retyped, the next review only needs to confirm that nothing changed.

## Spec gaps (NEEDS_SPEC)

- Ticket Type is `Chore`, but the change alters behavior the owner sees, and the ticket requires that
  change. The review rule for Chore says no owner-visible behavior may change. When the change cannot
  be made without that, the result is NEEDS_SPEC because the ticket is not a Chore. On the edge path,
  the owner now sees these changes:
  - a stale-body PR body is no longer PATCHed when the PR head moved (commands/manage.md:869-877);
  - a new `needs-you: PR #<n> head moved ...` line appears under Needs you and asks the owner to do
    something by hand (commands/manage.md:872);
  - new `resolved: PR #<n> ...` lines appear in run logs (commands/manage.md:884-889);
  - stale-body `needs-you:` lines from earlier sessions now block Auto-merge until they are resolved
    (commands/manage.md:891-895, 905-906);
  - the drive loop keeps going after passes it used to stop on (scripts/drive-loop.sh:86).

  The ticket's own Scope admits this ("No behavior the owner sees changes on the normal paths"), and
  ENG-039-ticket-1.md item 2 already raised it ("Feature or Bug might fit better"). This matters
  because acceptance-test does not run on a Chore. The new acceptance cases in
  tests/acceptance/test_drive_loop.py were written by the implementer, and no acceptance gate has
  checked them.
  **To decide (ticket agent / manager):** retype the ticket. Bug fits, because both Source backlog
  items are defects, and the drive-loop create and delete rows already fail with the stale-body glob
  removed, which is the base behavior (implementer mutation 1). Feature also fits. Then route the
  ticket through acceptance-test.

## Blocking findings

None in the code or prose.

## Acceptance criteria

1. Create-only and delete-only passes are logged `changed=yes`, and the tests fail without the stale-body
   glob: **pass**. tests/acceptance/test_drive_loop.py:93-98 and 152-164. The create row expects
   `["yes","no"]` and the file present afterwards. The delete row expects `["yes","no"]` and the file
   gone. Both rows check that the stub really acted before they check the log. Without
   `"$project"/reports/pr-*-stale-body-*.md` in scripts/drive-loop.sh:86, the before and after hashes
   match, so each row yields `["no"]`. The implementer's mutation 1 recorded exactly that failure.
2. An unchanged pass still logs `changed=no`, and existing assertions are kept: **pass**. Row 3
   (`[UNCHANGED]` -> `["no"]`) fails if change detection always reports yes (mutation 2). CASES and the
   other tests are untouched. Only the STUB string gained a key.
3. Fresh-session loop names every hashed input: **pass**. commands/manage.md:738-740 lists the graph,
   the board, BACKLOG.md, discovery.json, `reports/*-rca.md`, `reports/pr-*-stale-body-*.md`, and
   checkpoint `milestone`. That is exactly what `fingerprint()` hashes (drive-loop.sh:84-88). The
   dropped "(a terminal pick changes none of them)" was no longer true: manage.md:684 runs backlog
   intake on terminal picks too, and those picks file handoff items on the board.
4. tech-lead.md describes the first-line comment, the full body, and that the comment is not Merge
   risk or Review focus: **pass**. agents/tech-lead.md:96-100. The form is `<!-- stale-body head: <SHA> -->`
   with the full SHA pushed.
5. PATCH only when the recorded SHA equals the head; a missing SHA gets the same handling; the file is
   kept and the PR is not auto-merged: **pass**. manage.md:859-871 reads `state,headRefOid`, PATCHes
   only on Equal, and on Different or no form sends no PATCH and keeps the file. Auto-merge then fails
   on manage.md:907 (file exists) and on 905-906 (open line).
6. Head moved, with checks at tech-lead return, two Batch gate entries, and Auto-merge, across two
   sessions: exactly one head-moved line, and it names the hand route: **pass**. manage.md:871-874
   logs the line only when no run log of the project holds an open one for that PR and file. The open
   rule (891-895) spans all `run-*.md`. The line's text names "replace the PR body by hand ... then
   delete <file>".
7. Owner replaced the body and deleted the file between sessions: the next check point logs
   `resolved:`, nothing appears under Needs you, and Auto-merge is not blocked: **pass**. The sweep at
   manage.md:887-889 logs `(deleted by owner)` for the gone file. The open rule then closes the line,
   and 230-231 and 905-906 exclude it. See non-blocking note 1 on which check point runs the sweep.
8. One fixed `resolved:` form, and the open rule spans all run logs; retry fails then succeeds:
   **pass**. Line 886 has the fixed form. Equal + success closes the item with `(retried)` in the
   second session's log, and 891-895 closes the first session's line.
9. tech-lead.md and manage.md agree on the name, the comment form, and apply/keep/delete: **pass**.
   Both use the same path pattern and the same literal comment. manage.md:862 points back to
   tech-lead.md. tech-lead.md makes no statement about apply or keep that conflicts with manage.md.
10. Pre-existing tests keep their assertions: **pass** (diff reviewed; no assertion edited).
11. CHANGELOG Unreleased entry: **pass**. CHANGELOG.md:5-13. The edit to the older stale-body entry
    (14-20) adds the head condition and contradicts nothing.
12. No INVARIANTS regressions: **pass**. The diff adds no `gh pr create`, `ready`, or `merge`. Every
    path that keeps the file also leaves Auto-merge's no-stale-body-file condition failing.

## Invariants touched

- Merging stays gated: **holds**. The only new gh call is the read-only `gh pr view --json state,headRefOid`.
- Rules agree across agents: **holds**. I grepped agents/, commands/, pipelines/, references/, docs/,
  and README.md for stale-body, `needs-you`, and `resolved:`. Only tech-lead.md and manage.md state the
  rule, and they agree. docs/guide.md:330 says "until one changes nothing", which is consistent.
- Plugin paths stay portable: **holds** (no new plugin path references).
- State upgrades are never skipped: not on its Paths. The stale-body file gains a first line, and run
  logs gain a line type. The ticket's Out of scope decides that existing files without the comment
  stay unapplied, and a migration could not recover their SHA. Old closure lines that lack the fixed
  form are covered by the gone-file sweep. No migration is needed.

## Checklist and REPO.md review checklist

- spec-checklist: Key surfaces are unchanged (no checkpoint or graph field). Nothing out of scope is
  implemented. No invented constants. The engine-invariant items are covered above.
- Every diff: no REPO.md field changed. CHANGELOG has an entry. No `${CLAUDE_PLUGIN_ROOT}` paths were
  added. The rule-consistency grep is done (above).
- Engine prompts: each new step traces to the manager. It reads `gh pr view` and `reports/run-*.md`,
  both available in a drive pass, and writes to the current run log. tech-lead has the SHA it pushed.
  Nothing requires a dialog, and nothing writes outside the state dir.
- Scripts: the drive-loop.sh fingerprint is not a destructive step. An unmatched glob is passed
  literally to `cat`, which logs an error to /dev/null and still hashes the other inputs, the same as
  the existing `*-rca.md`. Glob order is sorted, so the hash is deterministic.

## Linter

`commands.lint` (bash -n, py_compile, shellcheck -S warning) passed clean in the scratch.

## Review bot

REPO.md has no `reviewBot` block, so this step was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Conventions

- The test follows the existing table + `subTest` loop (test_drive_loop.py:140-150 `test_cost_totals`
  over `CASES`). The new stub key follows the `changed` key (STUB lines 23-25).
- The fingerprint comment and line wrap match the surrounding script.

## Non-blocking notes

1. manage.md:857-858 says the Batch gate entry check runs "for every such file present". The sweep
   at 887-889 runs "At each check point". When the owner has deleted the only file, a reader could
   take the Batch gate entry to be no check point at all. Auto-merge consideration (859) still runs the
   sweep, so criterion 7 holds. Rewording to "each time you enter the Batch gate, before step 1" (and
   keeping "for every such file present" for the per-file check) would remove the ambiguity.
2. The Final summary is built from the current run log (manage.md:225). A head-moved line from an
   earlier session is not repeated (once per file), so later sessions surface the PR only through
   Auto-merge's "list it under Needs you with the reason" (914). That works, but the open line itself
   is not re-listed.
3. The implementer flagged this as out of scope: a failed retry with an equal head logs a new
   `needs-you:` line at every check point. One `resolved:` line closes all of them. The log is noisy
   but correct.
4. manage.md:879 is a prose line of about 130 characters. The file otherwise wraps prose near 100
   characters.
5. The stub writes `<!-- head: %d -->`, not the real `<!-- stale-body head: ... -->` form. This does
   not affect the fingerprint test, but the real form would make the fixture self-documenting.

## Coverage

Reviewed: CHANGELOG.md, agents/tech-lead.md (step 3 and the surrounding steps 1-6), commands/manage.md
(Run log, Final summary, Fresh-session loop, Batch gate step 4, Recorded PR head, Stale PR body,
Auto-merge), scripts/drive-loop.sh (whole file), and tests/acceptance/test_drive_loop.py (whole file).
REPO.md, INVARIANTS.md, spec-checklist.md, LESSONS.md, CONTEXT.md, and PROJECT.md were loaded.
Not run, per role: acceptance tests (I judged them by reading). No LSP was available. Not reviewed:
nothing.
