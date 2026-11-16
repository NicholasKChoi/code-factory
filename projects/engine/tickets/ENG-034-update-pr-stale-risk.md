# ENG-034: Rewrite update PR bodies pushed before a non-fast-forward stop

- **Type**: Bug
- **Component**: agents
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 45 (prose in agents/tech-lead.md "No blockers or untested hotspots" step 3 and Report back; commands/manage.md Batch gate step 4's non-fast-forward sentences, a new Stale PR body paragraph in Batch gate, and one Auto-merge condition; no code)
- **Depends on**: ENG-031, ENG-033
- **On merge**: none
- **Source**: BACKLOG.md item "tech-lead update path: update PRs pushed before a non-fast-forward rejection keep their old body and merge risk" (found by tech-lead on ENG-011)

## Context

Tech-lead pushes every task bottom up (step 3) and only then rewrites PR bodies (step 5). A push rejected
as non-fast-forward stops the run at step 3, so every update PR pushed earlier in that run has new
commits at its head but still carries its old body, including the old `## Merge risk`. The manager then
records those PRs as `in_review` and babysits them (`commands/manage.md` Batch gate step 4), and
Auto-merge qualifies a PR on "the merge risk the tech-lead wrote in its body", so it can merge a
reworked PR on a risk rating that was written for different code. Root cause: the body rewrite is
ordered after all pushes with no rule for the partial-push stop. No test covers it: these are agent
instructions, and the only non-fast-forward test (`tests/acceptance/test_push.py`) covers the script.
The same defect pattern (a head moved with no body rewrite) exists nowhere else: rebase and babysitter
pushes do not change the diff's meaning for the risk rating and are out of scope.

A body rewrite can itself fail, and nothing in the manager's state records body staleness across
mode runs. A `needs-you:` line lives in one run log (`commands/manage.md` Run log: a new `run` or
`drive` pass starts a fresh log once the previous one has an `ended` line), so a later pass would not
see it, and Batch gate step 1 skips a task whose recorded `headSha` equals its tip, so no later
tech-lead run rewrites the body either. Babysit GREEN merges through Auto-merge without entering the
Batch gate. The durable record is therefore a file: the body tech-lead could not apply, saved under
`$PROJECT_DIR/reports/` with a per-PR name, which persists in the committed state until the manager
closes it.

Existing reports already hold `pr-<n>-body*.md` files written ad hoc for normal-path PATCHes (for
example `pr-35-body.md`, `pr-57-body-2.md`), so a marker named that way would collide with them; the
marker needs its own name.

ENG-031 (not yet integrated) edits the same two places: tech-lead step 3 ends up never pushing a
base-only branch (only batch members are pushed), and Batch gate step 4 gains the base-only marker in
the task list and "the manager records only pushed heads as before". ENG-033 (not yet integrated, depends on
ENG-031) edits the same sentences of Batch gate step 4 this ticket rewrites: in its end state the
blockers-before-push clause ("the tasks stay `tested` and nothing is pushed") and the non-fast-forward
clause state that they cover batch members only, since a task skipped in step 1 is already `in_review`.
This ticket builds on ENG-033's end state of step 4 (which includes ENG-031's) and on ENG-031's end
state of tech-lead step 3, and changes only the non-fast-forward rule within them.

## Scope

- `agents/tech-lead.md`, "No blockers or untested hotspots", step 3's non-fast-forward sentences, read
  at ENG-031's end state (step 3 pushes batch members only, never a base-only branch); keep this hunk
  to the non-fast-forward rule:
  - When a push is rejected as non-fast-forward, before reporting, rewrite the body of every update PR
    this run already pushed, whole and from the current diff, by step 5's rule (Merge risk, Review
    focus, stack footer regenerated) and with step 5's `gh api` PATCH. New-task branches pushed earlier
    have no PR and get none; a base-only branch was not pushed and its PR is not touched. The stop
    still pushes nothing further, opens no PR, and never force-pushes.
  - The report verdict keeps the `NEEDS HUMAN REVIEW - no PRs opened` wording, and step 3 says that
    "no PRs opened" means no PR was created (already-open update PRs may have new heads and bodies).
  - (respec 2) For a body rewrite that fails, tech-lead saves that body to
    `$PROJECT_DIR/reports/pr-<PR number>-stale-body-<k>.md` (`pr-<number>` is the Reports id in
    `references/common.md`; `<k>` the next free number, never overwriting; outside the scratch
    checkout it removes) and names the PR and the file in its report.
- `agents/tech-lead.md`, Report back: on the non-fast-forward stop the report keeps the pushed-SHA
  list (branch, SHA, new or update) and states, per pushed update PR, whether its body was rewritten
  or the rewrite failed with the saved body file. Step 5 itself is unchanged for the normal path.
- `agents/tech-lead.md`, "Blockers found": its "Push nothing" paragraph and "\"no PRs opened\" covers
  that" stay unchanged; nothing is pushed on that path, so bodies stay correct.
- `agents/tech-lead.md` `description` front matter: not edited by this ticket ("with blockers it pushes
  and opens nothing" describes the pre-push blockers path; ENG-031 owns any other change there).
- (respec 2) `commands/manage.md`, Batch gate, a new **Stale PR body** paragraph beside **Recorded PR
  head** (after the numbered steps; it does not edit step 1, which ENG-031 and ENG-033 rewrite). It
  states the marker and its lifecycle:
  - A file `$PROJECT_DIR/reports/pr-<n>-stale-body-<k>.md` whose PR is still open is an open stale-body
    item: the PR's body does not match its head. The file, not a run-log line, is the record, so it
    holds across run logs and sessions. A file whose PR is merged or closed is no longer an item.
  - (respec 3) When the manager checks: at each retry point below, the manager reads the PR's state
    before PATCHing; when the PR is merged or closed it deletes that PR's stale-body files by exact
    path, logs the closure, and does not PATCH. A file for a PR merged or closed between checks is
    therefore deleted at the next Batch gate entry.
  - Retry: the manager PATCHes the body from the file
    (`gh api --hostname <host> -X PATCH repos/<repo>/pulls/<n> -F body=@<file>`, host and repo from
    `REPO.md`), once at each of: when tech-lead returns with a failed rewrite; each time the manager
    enters the Batch gate, before step 1, for every file present; and whenever Auto-merge considers
    that PR (which covers babysit GREEN, since it merges through Auto-merge). With more than one file
    for a PR, the highest `<k>` is used and the rest are deleted.
  - A failed retry logs a `needs-you:` line naming the PR, the file, and that command, and puts it
    under Needs you; the file stays.
  - Close: the item closes when a retry succeeds, or when a later tech-lead report states that PR's
    body was rewritten (normal-path update or this stop); in the latter case the file is stale and is
    not applied. Closing means the manager deletes that PR's stale-body files by exact path and logs
    the closure. A tech-lead run that saves a new file for the PR supersedes older ones (deleted).
- (respec 3) `commands/manage.md`, Batch gate step 4, the non-fast-forward sentences only (from "A
  non-fast-forward rejection is a human-stop too" through "stays `tested`"), read at ENG-033's end
  state, which includes ENG-031's. ENG-031 edits other parts of this step (the base-only marker in the
  task list, recording only pushed heads); ENG-033 edits this same sentence range and the
  blockers-before-push clause before it, to say they cover batch members only. This hunk keeps
  ENG-033's batch-members-only restriction on the non-fast-forward clause and adds: pushed updates
  arrive with rewritten bodies, and each update whose rewrite tech-lead reports failed is handled by
  Stale PR body (first retry now). The recording of pushed heads, `in_review`, babysitting, and Rebases
  are unchanged in meaning.
- (respec 2) `commands/manage.md`, Auto-merge: one added condition, that no stale-body file exists for
  the PR after the retry Stale PR body requires at that point. The other conditions are unchanged.
  Mode `babysit` is not edited: its "merge the PR if it qualifies under Auto-merge" picks the condition
  up.
- Docs made untrue: grep `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, README.md for
  other statements of the non-fast-forward stop, of "no PRs opened" on that path, and of Auto-merge's
  qualifying conditions. At the base the search finds only tech-lead.md step 3, manage.md Batch gate
  step 4, and manage.md Auto-merge (docs/guide.md and README.md mention auto-merge without listing
  conditions).
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** changing `scripts/push.sh`; pushing PR bodies on the blockers-before-push path (nothing
is pushed there, so bodies stay correct); retrying or forcing the rejected push; a failed body PATCH on
the normal path (step 5); Auto-merge rules other than the one condition; Batch gate step 1's skip rule;
a new checkpoint or graph field for body staleness; the existing ad hoc `pr-<n>-body*.md` report files.

## Diagrams

Changes a core control loop (Batch gate, Auto-merge, tech-lead's push-then-describe order).

```mermaid
flowchart TD
  subgraph read
    A[gh pr view per branch: new or update]
    M[manager enters Batch gate or Auto-merge considers PR n]
  end
  subgraph act
    B[push.sh bottom up, batch members only] -->|rejected non-fast-forward| C[stop: no further push, no gh pr create]
    C --> D[gh api PATCH body of each update PR already pushed]
    D -->|PATCH failed| S[save reports/pr-n-stale-body-k.md]
    M -->|file exists, PR open| R[manager retries PATCH from file]
  end
  subgraph record
    D --> E[report: pushed SHAs, bodies rewritten or failed with file]
    S --> E
    E --> F[manager records headSha, in_review, babysit; first retry]
    F --> R
    R -->|fails| N[needs-you line; file stays; PR does not qualify for Auto-merge]
    R -->|succeeds| X[file deleted, item closed]
    T[later tech-lead report: PR n body rewritten] --> X
    P[PR merged or closed, seen at a retry point] --> X
  end
  A --> B
  B -->|all pushed| G[open new PRs, rewrite every body]
```

## Acceptance criteria

- [ ] tech-lead.md states that on a non-fast-forward rejection, each update PR already pushed in the run has its body rewritten whole from the current diff, Merge risk included, before the report.
- [ ] tech-lead.md states the stop still pushes nothing further, opens no PR, and does not force-push, and that new-task branches pushed earlier get no PR or body.
- [ ] (respec 2) tech-lead.md's report on that stop keeps the pushed-SHA list and states per pushed update PR whether its body was rewritten or the rewrite failed; a failed one names the saved file, whose name is `pr-<PR number>-stale-body-<k>.md` under `$PROJECT_DIR/reports/`, never overwritten and not inside the scratch checkout.
- [ ] tech-lead.md step 3 keeps the verdict `NEEDS HUMAN REVIEW - no PRs opened` and states that it means no PR was created; the "Blockers found" "Push nothing" paragraph is unchanged. (respec 1)
- [ ] (respec 2) manage.md states that an existing stale-body file for a still-open PR is an open item, independent of any run log: reading the prose against "the rewrite failed in one `drive` pass whose log has ended; a new pass starts with a fresh log" yields that the new pass still finds the item, retries the PATCH on entering the Batch gate, and does not auto-merge the PR while the file remains.
- [ ] (respec 2) manage.md states the retry points: at tech-lead's return, on each Batch gate entry before step 1, and whenever Auto-merge considers the PR; reading babysit GREEN for a PR with a stale-body file against the Auto-merge section yields a retry and no merge if it fails.
- [ ] (respec 2) manage.md states the item closes, and the file is deleted, on a successful retry or when a later tech-lead report states that PR's body was rewritten (the file then not applied), and that a file for a merged or closed PR is no item; a failed retry logs a `needs-you:` line naming the PR, the file, and the command.
- [ ] (respec 3) manage.md states that at each retry point the manager reads the PR's state first, and a file whose PR is merged or closed is deleted there without a PATCH; reading the prose against "PR merged by the owner between passes, file still present" yields the file deleted at the next Batch gate entry and no PATCH sent.
- [ ] (respec 2) Auto-merge has exactly one added condition (no stale-body file for the PR after the retry); its other conditions read as before, and no checkpoint or graph field is added.
- [ ] (respec 3) The manage.md diff against ENG-033's end state (which includes ENG-031's) has hunks only in Batch gate step 4's non-fast-forward sentences, the new Stale PR body paragraph in Batch gate, and the Auto-merge conditions; step 4's non-fast-forward clause still states it covers batch members only, and the blockers-before-push clause reads as ENG-033 leaves it; the tech-lead.md diff against ENG-031's end state leaves step 5's normal-path rule unchanged.
- [ ] No INVARIANTS.md regressions: nothing added calls `gh pr create`, `ready`, or `merge`, and tech-lead.md and manage.md agree on what was pushed, which bodies were rewritten, the stale-body file name, and how a failed rewrite is recorded and closed.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] The existing acceptance tests keep their assertions.

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: a failed body rewrite had no recorded marker Auto-merge could read, no reachable retry (step 1 skips the task once its head is recorded), a vague "no PRs opened" criterion, and an either/or on the description.
- Changed: a failed rewrite is saved to a reports file and recorded as an open `needs-you:` line (existing Auto-merge exclusion); the manager retries the PATCH itself at tech-lead return and each later Batch gate; the description and Blockers-found text stay unchanged; the manage.md hunk is widened to step 4's non-fast-forward sentences.
- No branch work exists yet; nothing to keep.

## Re-spec 2 - 2026-11-15

- Underspecified: the `needs-you:` marker died with its run log, babysit GREEN could merge without passing the Batch gate, the saved file name could collide with existing ad hoc `pr-<n>-body*.md` reports, and the overlap with ENG-031 on tech-lead step 3 and Batch gate step 4 was undeclared.
- Changed: the saved `pr-<n>-stale-body-<k>.md` file is the durable marker; a new Batch gate Stale PR body paragraph defines retry points (tech-lead return, each Batch gate entry, each Auto-merge consideration) and closure (successful retry or later tech-lead rewrite, file deleted); Auto-merge gains one condition; Depends on ENG-031 and Scope reads its end state.
- No branch work exists yet; nothing to keep.

## Re-spec 3 - 2026-11-15

- Underspecified: Batch gate step 4's non-fast-forward sentences are also edited by ENG-033 (batch members only), but the ticket depended only on ENG-031 and called ENG-033's edits "other parts of this step"; and when the manager deletes a file for a merged or closed PR was not stated.
- Changed: Depends on ENG-031, ENG-033; the step 4 hunk reads ENG-033's end state and keeps its batch-members-only wording; criterion 9's diff base is ENG-033's end state; the manager checks PR state at each retry point and deletes a merged or closed PR's files there without a PATCH.
- No branch work exists yet; nothing to keep.
