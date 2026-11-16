# ENG-039: Bind a stale-body file to its PR head and count it in the drive loop's change check

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated; Rules agree across agents
- **Unverified assumptions**: `gh pr view <n> --json headRefOid` returns the PR's current head commit SHA, the same value `git push` leaves on the branch; GitHub renders an HTML-comment line at the top of a PR body invisibly and keeps it in the stored body; that comment line does not change what the manager reads as the body's Merge risk in Auto-merge, nor what tech-lead's whole-body rewrite (step 5, with the step 6 stack footer regenerated) produces, since that rewrite keeps nothing from the old body
- **LOC estimate**: 55 (drive-loop.sh fingerprint 1 line plus test cases; prose in agents/tech-lead.md step 3 and commands/manage.md Stale PR body, Auto-merge, Final summary and Fresh-session loop; no other code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md items "drive-loop.sh 'unchanged pass' check does not look at reports/pr-*-stale-body-*.md" and "Stale-body file can be applied after its PR head moved" (both found on the stale-PR-body ticket's implementation and review)

## Context

The stale-body feature (integrated: `agents/tech-lead.md` "No blockers or untested hotspots" step 3,
`commands/manage.md` Batch gate "Stale PR body" and Auto-merge) saves a body tech-lead could not PATCH
as `$PROJECT_DIR/reports/pr-<n>-stale-body-<k>.md` and has the manager retry it. Three gaps remain.

1. `scripts/drive-loop.sh` `fingerprint()` hashes the graph, the board, BACKLOG.md, discovery.json,
   `reports/*-rca.md` and the checkpoint `milestone`. A pass whose only effect is creating or deleting a
   stale-body file (a successful retry, a closure for a merged PR, a superseded file) leaves the hash
   equal, so the loop logs `changed=no` and stops while that work is unfinished. Not caught because
   `tests/acceptance/test_drive_loop.py` drives the fingerprint only through `TASK-GRAPH.md` edits.
   `commands/manage.md` Fresh-session loop also lists only three of the inputs the script hashes.
2. The file records the body for the diff at tech-lead's push, but nothing records which head that was.
   After the PR head moves (a rebase, a babysitter fix, a later push) the manager still PATCHes the
   file, so the PR shows a body written for different code, including its Merge risk, which Auto-merge
   reads.
3. A failed retry logs a `needs-you:` line, but nothing says how a later closure resolves it. Run logs
   are append-only and one per session (manage.md Run log, `reports/run-*.md`), and Auto-merge's "no
   `needs-you:` line is open on it" has no rule for when a line stops being open, within a session or
   across sessions.

A tech-lead update run happens only when a task is `tested` and its branch tip differs from its PR's
recorded head (manage.md Batch gate step 1); a task whose head moved by a rebase or babysitter fix has
its recorded head updated to match, so it is skipped and no tech-lead run rewrites its body until new
commits land on the branch.

Why the gates missed it: gap 1 had no drive-loop test that changes anything but `TASK-GRAPH.md`; gaps 2
and 3 are prompt rules in tech-lead.md and manage.md, which no test exercises, and the stale-body
ticket's review read the retry only against an unmoved head and a single session. Same defect
elsewhere: `fingerprint()` is the only change check; the open-`needs-you:` reading in Auto-merge and
Final summary is the only other place that relies on a stale-body line being open.

## Scope

This fixes owner-visible behavior on edge paths of the stale-body mechanism and the drive loop's stop
check: the loop continues after a pass that only created or deleted a stale-body file; a body is no
longer PATCHed onto a head it was not written for; a head-moved `needs-you:` line and `resolved:` lines
appear in run logs; stale-body `needs-you:` lines from earlier sessions block Auto-merge until resolved.
Normal paths are unchanged.

- `scripts/drive-loop.sh`, `fingerprint()`: also hash the stale-body files
  (`$project/reports/pr-*-stale-body-*.md`, contents, same missing-file handling as the `*-rca.md`
  glob), so creating, changing, or deleting one counts as a changed pass. Update the comment above the
  function that lists what a pass changes.
- `tests/acceptance/test_drive_loop.py`: a case where a pass's only effect is creating a stale-body
  file, and one where it only deletes one, each logged `changed=yes`; extend the claude stub with a step
  key for that, in the style of its `changed` key.
- `commands/manage.md`, Fresh-session loop: the sentence listing what a pass must change to continue
  names every input the script hashes (it lists three; the script hashes more), without a count.
- `agents/tech-lead.md`, step 3 (the failed-PATCH save): the saved file's first line is a fixed-form
  HTML comment holding the PR head SHA the body was written for (the SHA tech-lead pushed for that
  PR), so it is invisible when the file is applied as the body; the rest of the file is the complete
  body. State that the comment line is not part of the Merge risk or Review focus content. Name the
  comment's form once, and manage.md uses the same form.
- `commands/manage.md`, Batch gate "Stale PR body":
  - Before a retry PATCH, compare the file's recorded SHA with the PR's current head
    (`gh pr view <n> --json headRefOid`, alongside the state read the paragraph already requires).
    Equal: PATCH as today. Different, or the file has no recorded SHA: send no PATCH and delete
    nothing; the file stays as the open item, so Auto-merge's no-stale-body-file condition still blocks
    the PR. The file is never applied to a head it was not written for. (respec 1)
  - Head-moved `needs-you:` line, logged once per file: the line names the PR, the file, that the PR
    head moved after the body was written, and the owner's route out. The manager logs it only when no
    run log of the project already holds an unresolved head-moved line for that PR and file, so later
    check points and passes add nothing. (respec 1)
  - Owner's route out of the head-moved case: replace the PR body by hand with one written for the
    current head, then delete the file; the manager's next check finds the file gone and closes the
    item. A later tech-lead update run for the PR (the task back to `tested` with a branch tip that
    differs from the recorded head, per Batch gate step 1) also closes it under the existing "later
    tech-lead report that states the PR's body was rewritten" rule. The `needs-you:` line names the
    hand route; the update run is not forced by the manager. (respec 1)
  - Resolution marker: every closure of a stale-body item (successful retry, PR merged or closed,
    later tech-lead rewrite, superseding file, owner deleting the file) appends to the current run log
    a line in one fixed form starting `resolved: PR #<n>` and naming the file. At each check point, a
    stale-body `needs-you:` line whose file no longer exists and has no resolving line gets one then.
    Every Batch gate entry is a check point for this sweep, also when no stale-body file is present.
    (respec 1, respec 2)
  - Open rule: a stale-body `needs-you:` line (failed retry or head moved) is open until a later
    `resolved: PR #<n>` line for the same PR and file exists in any of the project's run logs
    (`$PROJECT_DIR/reports/run-*.md`, all of them, not only the current one; "later" means later in
    the same log or in a log created after it). An open line is listed under Needs you and blocks
    Auto-merge; a resolved one does neither. (respec 1)
- `commands/manage.md`, Auto-merge and Final summary: where they read open `needs-you:` lines, point
  at the open rule above for stale-body lines. Other `needs-you:` lines keep today's handling.
  (respec 1)
- Docs made untrue: grep `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, README.md and
  CHANGELOG.md for the stale-body file's contents and retry rule, and for the drive loop's stop
  condition (`docs/guide.md` "driveOnAnswer" paragraph says "until one changes nothing" without a list
  and needs no edit unless it contradicts). The CHANGELOG `## Unreleased` entry for the stale-body
  feature says a retry happens while the file exists; fix it only if it contradicts the new head rule,
  and add one entry for this change.

**Out of scope:** automatically re-running tech-lead for a PR whose head moved (the owner decides, as
Scope states); the normal-path body PATCH (step 5); the rebase and babysitter pushes; other drive-loop
logic; a new checkpoint or graph field; changing the `pr-<n>-stale-body-<k>.md` name or the highest-`<k>`
rule; making existing files without a recorded SHA apply (they are treated as unrecordable, per Scope);
the open rule for `needs-you:` lines that are not about a stale-body file.

## Diagrams

Changes a core control loop (the Stale PR body retry and the drive loop's change check).

```mermaid
flowchart TD
  subgraph read
    F[stale-body file for PR n] --> S[gh pr view n: state, headRefOid]
    L[all run-*.md: unresolved needs-you for PR n and file?]
  end
  subgraph act
    S -->|merged or closed| X[delete file, no PATCH]
    S -->|open, head equals recorded SHA| P[PATCH body from file]
    S -->|open, head differs or no SHA| K[no PATCH, file stays]
    G[file gone: owner patched by hand and deleted it] --> C
  end
  subgraph record
    P -->|ok| C[delete file if present, log resolved: PR #n file]
    P -->|fails| N[needs-you: PR, file, command]
    K --> L
    L -->|none| M[needs-you once: head moved; owner patches body and deletes file]
    L -->|already logged| Q[log nothing; Auto-merge stays blocked]
    X --> C
    C --> D[drive-loop fingerprint changes: pass counts as changed]
    N --> E[fingerprint unchanged unless a file was created or deleted]
  end
```

## Acceptance criteria

- [ ] Regression: a drive-loop pass whose only effect is creating a stale-body file, and one whose only effect is deleting one, are each logged `changed=yes`. The create-only and delete-only cases in `tests/acceptance/test_drive_loop.py` fail at the base (the pass is logged `changed=no` and the loop stops) and pass with the fix; each also fails if the stale-body files are dropped from the change check. (respec 2)
- [ ] A pass that changes none of the inputs, stale-body files included, is still logged `changed=no` and stops the loop; existing drive-loop tests keep their assertions.
- [ ] manage.md's Fresh-session loop names every input the script's change check covers, stale-body files included.
- [ ] tech-lead.md states that a saved stale-body file begins with an HTML-comment line in one fixed form holding the PR head SHA the body was written for, that the rest of the file is the complete body, and that the comment line is not part of the Merge risk or Review focus content. (respec 1)
- [ ] manage.md states that the retry PATCH is sent only when the file's recorded SHA equals the PR's current head: reading the prose against "the PR head moved between tech-lead's save and the retry" yields no PATCH, the file kept, and the PR not auto-merged; a file with no recorded SHA is handled the same way.
- [ ] Reading manage.md against "head moved; the item is checked at tech-lead return, at two later Batch gate entries, and at an Auto-merge consideration, across two sessions" yields exactly one head-moved `needs-you:` line for that PR and file, and that line names the owner's route out (replace the body by hand, then delete the file). (respec 1)
- [ ] Reading manage.md against "owner replaced the body and deleted the file between sessions" yields a `resolved: PR #<n>` line naming the file at the next check point, no entry under Needs you, and no open-line block on Auto-merge; a Batch gate entry with no stale-body file present counts as that check point. (respec 2)
- [ ] manage.md states one fixed `resolved: PR #<n>` line form that every stale-body closure appends, and that a stale-body `needs-you:` line is open until a later such line for the same PR and file exists in any of the project's run logs: reading it against "retry fails in one session, succeeds in the next" yields a resolving line in the second session's log, no entry under Needs you, and no open-line block on Auto-merge. (respec 1)
- [ ] tech-lead.md and manage.md agree on the file's name, its first-line comment form, and when the file is applied, kept, or deleted.
- [ ] Pre-existing tests keep their assertions.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions: nothing added calls `gh pr create`, `ready`, or `merge`, and no path auto-merges a PR whose stale-body file remains.

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the head-moved branch had no once-per-file log rule and no owner route out; the HTML-comment happy path was not an assumption; "resolves the earlier `needs-you:` line" had no fixed marker and no rule for which run logs count.
- Changed: Scope adds the once-per-file head-moved line naming the hand route (patch body, delete file) plus the existing tech-lead-rewrite closure, a fixed `resolved: PR #<n>` marker for every closure, and an open rule across all `reports/run-*.md`; Unverified assumptions add GitHub's comment rendering and the Merge risk and rewrite non-impact; criteria 4, 6, 7, 8 rewritten.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-15

- Underspecified: the ticket was typed Chore though it changes owner-visible behavior (review 1), so it had no regression criterion and skipped acceptance-test; manage.md could be read as making a Batch gate entry with no stale-body file no check point.
- Changed: Type Bug (Priority high, edge path broken), Context adds why the gates missed it, Scope's opening sentence states the owner-visible changes and the sweep line says every Batch gate entry is a check point; criterion 1 names the `test_drive_loop.py` create-only and delete-only cases as the regression tests that fail at the base, criterion 7 covers the no-file Batch gate entry.
- Branch tip d10ead4 stands: review 1 found criteria 1-6 and 8-12 met as written. Criterion 7 also holds through Auto-merge's sweep; the only new work is rewording manage.md Stale PR body so the Batch gate entry is plainly a check point without a file present. The acceptance cases still need the acceptance-test gate.


## Rework 1 - 2026-11-15 (review, text)

Review bounced at tip d10ead48f87cc01f546628a139da702332049c0f for the ticket type only (retyped Bug in Re-spec 2); the code
passed. Report: reports/ENG-039-review-1.md. Criteria unchanged.

Findings:

- commands/manage.md Stale PR body (~857 vs ~887): "each time you enter the Batch gate, before step 1, for every such file present" can be read as an entry with no stale-body file not being a check point; criterion 7 (respec 2) requires every Batch gate entry to be one. (text)

Required fixes:

- [x] Reword that sentence so every Batch gate entry is a check point whether or not a stale-body file is present (the sweep then finds nothing to do); keep every other rule of the section as it is.
- [x] Rebase the branch onto current origin/main first (it moved after PR #82 merged; manage.md changed) and resolve any conflict without changing meaning; rerun commands.lint, commands.unit, and the drive-loop acceptance file.
