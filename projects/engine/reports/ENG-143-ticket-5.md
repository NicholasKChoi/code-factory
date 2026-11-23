# ENG-143 ticket re-spec 2 (report 5)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-143-rebase-open-pr-onto-base-through-script.md`

## Summary

"Rebase an open PR that fell behind the base through rebase.sh, not an implementer rework": a Bug in the `scripts` component, Risk high, about 120 business-logic lines (up from 90). It still fits in one ticket and depends on nothing. It folds in all 3 gaps and every note from spec-gate-4:

- **Gap 1, the `--expect` source.** Before the call, Rebases runs `checkout.sh task` on the task, with the pre-call record and own-commit check when the checkout existed. That call creates the checkout when it is absent and takes in a tip that a babysitter FIXED push left only on origin. If the sync fails, the manager logs an `issue:` line, lists the task under Needs you, and does not call `rebase.sh`. Next, a separate Bash call reads the tip with `git -C <checkout> rev-parse <branch>`, and the manager writes that SHA literally into the `rebase.sh` call. There is no command substitution inside the allow-listed call. The `headSha` fallback is gone.
- **Gap 2, the `UNKNOWN` retry.** When the batched read reports `UNKNOWN` for an open `milestone=none` `in_review` row, step 0.4 keeps `lastBaseSha` at its old value. It still updates `openPRs`. The next pass then sees the base as moved and reads that PR again, whether or not the base actually moved. `lastBaseSha` has no other reader at origin/main (checked with `git grep`). No new checkpoint field is needed, so there is no migration.
- **Gap 3, qualification in a test.** The `rebase.sh` fork form now checks qualification itself, before any push:
  - the PR's `mergeStateStatus` must be `DIRTY` or `BEHIND`;
  - there must be exactly one graph row for the branch, read through `graph.sh list`, with milestone `none` and status `in_review`.

  If either check fails, the script exits 4 with a base-mismatch line. If it cannot read the graph, it exits 1. The manager's own selection is now only a pre-filter. A new table test covers `awaiting_merge`, a milestone row, no row, and the `CLEAN`, `UNKNOWN`, and `DRAFT` states against a `BEHIND` row that gets pushed. Its mutation record names two wrong selections: accepting `awaiting_merge` as well as `in_review`, and dropping the merge-state check. The in-flight-babysit skip stays in prose, and the ticket now says it can only remove a PR from the selection, never add one.
- **Notes.**
  - The `scripts/allow.sh` header line is named, and `scripts/` is added to the stale-statement grep.
  - The fork argument order is fixed as `fork --expect <tip> <child>` with exactly one child.
  - The usage table gains a malformed `<tip>`, `--merged` placed before and after `--expect`, and `--expect` with a hex old tip.
  - The `agents/tech-lead.md` statements are recorded as staying true.
  - The criss-cross merge base is recorded as edge behavior, with no extra handling.
  - The checkout test's mutation record names the realistic wrong reset: resetting whenever the fetched origin diverged, ignoring the pre-fetch tip.

All 13 criteria cover the script half (regression test, qualification table, expect, lease, already-contains, usage table, conflict, scratch cleanup), the checkout reset (regression test plus the guard still firing on a local commit), keeping pre-existing tests, the manage.md content, the stale statements, and invariants.

**New Unverified assumption:** a draft PR reports a real merge state, not `DRAFT`. I read this repo's open draft PRs #201 to #204 with `gh pr list`, and all report `CLEAN`/`MERGEABLE`. Merged PRs report `UNKNOWN`. Without this, `in_review` drafts could never read `DIRTY` and the trigger would never fire.

## Diagrams

One flowchart, since the change crosses components: reconcile pre-filter, `checkout.sh task` sync, the `lastBaseSha` hold, the `rebase.sh` fork form reading the graph and PR state, the push, `headSha`, the post-sync, and Needs you.

## Open questions

- owner (unchanged): how a conflicting base-behind PR could be resolved unattended (options A, B, or C). Until it is answered, such a PR goes under Needs you. This is an edge path.

## Overlap

None found.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main` printed no errors and 1 warning (`open-question`). The warning stands for the same reason spec-gate-4 gave: the question covers the conflict edge path, and the ticket says what happens in the meantime. This is a `high` ticket, so I skipped the spec-gate self-check; spec-gate runs on it.

## Checks run

- Quoted base text matches origin/main: the `scripts/allow.sh` header line, and `graph.sh list` exists.
- `lastBaseSha` has only the two reconcile mentions in `commands/manage.md`.
- I ran no mutation criteria: they are records for the implementer, not existing checks.

No scratch checkout was made.
