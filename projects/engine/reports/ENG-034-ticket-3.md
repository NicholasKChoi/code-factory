# ENG-034 ticket (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-034-update-pr-stale-risk.md
ticket-lint: clean.

## Summary

"Rewrite update PR bodies pushed before a non-fast-forward stop": Bug, component agents, Risk high, about 45 lines of prose (no code), Depends on ENG-031. Gate 2's gaps are folded in. The saved body file `$PROJECT_DIR/reports/pr-<PR number>-stale-body-<k>.md` is now the durable marker, so it no longer depends on a run log. A new **Stale PR body** paragraph in manage.md's Batch gate, placed beside Recorded PR head, says that a file for a still-open PR is an open item. The manager retries the PATCH at three points: when tech-lead returns, each time it enters the Batch gate (before step 1), and whenever Auto-merge considers the PR. The last point covers babysit GREEN, which merges through Auto-merge. A failed retry logs a `needs-you:` line and keeps the file. The item closes, and the manager deletes the file, when a retry succeeds or a later tech-lead report says that PR's body was rewritten; the stale file is not applied in that case. A file for a merged or closed PR is not an item. Auto-merge gets one added condition: no stale-body file for the PR after the retry. Babysit is not edited. Tech-lead step 3 and Batch gate step 4 are read as ENG-031 leaves them (batch members only are pushed; base-only branches are never pushed or touched).

Criteria cover:
- body rewrite on the stop, and no further push, PR, or force-push;
- the report format and the file name;
- the verdict wording;
- the item lasting across run logs, read against a scenario where a new drive pass starts a fresh log;
- the retry points, including babysit GREEN;
- closure and deletion;
- exactly one Auto-merge condition;
- a section-scoped diff against ENG-031's end state;
- invariants agreement;
- CHANGELOG;
- acceptance tests unchanged.

## Finding that shaped the name

Reports already holds ad hoc normal-path body files (`pr-35-body.md`, `pr-57-body-2.md`, `pr-59-body.md`, and others). A marker named `pr-<n>-body-<k>.md`, as the gate suggested, would make old files look like open items. The ticket uses `pr-<n>-stale-body-<k>.md` and lists the existing files as out of scope.

## Scope change versus gate 2's limits

Re-spec 1 kept the Auto-merge section unedited. This re-spec adds one Auto-merge condition so the file actually blocks a merge from babysit GREEN or a later pass. That is the gate's proposed fix, and the manager's brief asks for it.

## Diagrams

One flowchart (read/act/record) covering tech-lead's stop, the file save, and the manager's retry and closure loop.

## Open questions

none

## Overlap

- ENG-031 (Depends on): also edits tech-lead step 3 and Batch gate step 4. This ticket only changes the non-fast-forward sentences, read at ENG-031's end state. ENG-031 owns the tech-lead `description` (this ticket no longer claims it stays unchanged).
- ENG-033: edits Batch gate step 1, step 4's human-stop and non-fast-forward clauses ("batch members only"), and the skip sentence after step 5. Its batch-members-only clause and this ticket's rewrite of the same non-fast-forward sentences will need a textual merge when the second one lands; they do not conflict in meaning. The new Stale PR body paragraph avoids step 1.
