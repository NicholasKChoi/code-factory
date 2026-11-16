# ENG-032 review 1

- Branch: eng-032-prune-merged-openprs, tip fa21abd. Base: origin/main. Full review (first review).
- Verdict: **NEEDS_SPEC**

## Spec gaps (NEEDS_SPEC)

1. **The factory's own merges never reach the prune.** The ticket puts the prune in run step 0.4, for
   "every tracked PR step 0.2 found merged in this pass". But the factory merges most of its PRs itself:
   `commands/manage.md:826-828` (Auto-merge, run step 5) and `:871` (babysit mode, "On GREEN, merge the
   PR"). Each one then says "reconcile the row per `run` step 0 (Merges)". That is step 0.2 only. It sets
   the row `integrated` and never runs step 0.4.
   - In the same pass, step 0.4 has already run before step 5.
   - In the next pass, step 0.2 queries "the tracked PRs" (`manage.md:647-648`), and no file defines that
     term. If it means the `in_review`/`awaiting_merge` rows, an auto-merged PR's row is already
     `integrated`, so step 0.2 never "finds it merged" and its `openPRs` entry stays forever.
   - This repo runs `autoMerge.maxMergeRisk: high`, so this is the main merge path, not an edge case. The
     drift the ticket exists to stop goes on for most PRs.
   - The spec (ticket author / spec-gate on re-spec) must decide one of two things. The owner's
     "merged PRs only" decision already covers auto-merged PRs, so no new owner question is needed.
     (a) The Auto-merge passage (`manage.md:827`, "reconcile the row per `run` step 0 (Merges)") also
     removes the PR's `openPRs` entry. The simplest form moves the removal sentence from step 0.4 into
     step 0.2 Merges ("Merged → `integrated`, remove its `openPRs` entry ..."), so every reconcile that
     cites Merges inherits it.
     (b) "Tracked PRs" in step 0.2 is defined to include every `openPRs` key, so the next pass catches it.
   - The ticket's Scope names Batch gate, Rebases, and babysit as needing no change, but leaves out
     Auto-merge. Its Out of scope does not exclude it either, so the implementer could not add it under
     the current text.

## Blocking findings

These follow from gap 1. Both sentences become true once the re-spec closes the auto-merge path, and
then these text fixes are not needed. If the re-spec leaves auto-merge out, apply them verbatim.

- `CHANGELOG.md:5` - contract (text) - "so `openPRs` no longer accumulates merged PRs". This claims more
  than the change does: PRs the factory auto-merges keep their entry (gap 1). Facts to keep: run step 0.4,
  `checkpoint.json` `openPRs`, `headSha`, `rerunTally`, PRs step 0.2 found merged. Direction, if the
  re-spec does not cover auto-merge, replace the line with: "- `commands/manage.md` run step 0.4 removes
  the `checkpoint.json` `openPRs` entry (`headSha`, `rerunTally`) of each PR step 0.2 found merged."
- `commands/manage.md:812` - contract (text) - "A merged PR has no entry and is not refilled." The first
  half is untrue in two cases: an auto-merged PR (gap 1), and a PR step 0.2 found merged, between steps
  0.2 and 0.4. The criterion 2 fact (no refill from `gh pr view`; fill-once applies to open PRs only)
  must survive. Direction, if the re-spec does not cover auto-merge: "Never fill it for a merged PR."

## Acceptance criteria

1. Step 0.4 removes a merged PR's entry and names `headSha` and `rerunTally`: **pass** (`manage.md:657-658`).
   It covers only PRs found by step 0.2 (gap 1).
2. A merged PR's absent entry is not refilled; fill-once applies to open PRs only: **pass** on the
   no-refill rule (`manage.md:811-812`). The "has no entry" half overclaims (finding above).
3. No detection or handling of closed-unmerged PRs added: **pass** (the diff has no such text).
4. Every other doc statement about `openPRs` agrees, and the migration is unchanged: **pass** for
   statements that mention `openPRs`.
   - I grepped `commands/`, `pipelines/`, `agents/`, `references/`, `templates/`, `docs/`, `scripts/`,
     and README. The only hits are `pipelines/milestone.md:61` (initial `{}`) and the `manage.md`
     Batch gate, Rebases, and babysit `headSha`/`rerunTally` writes. All of these act on open PRs.
   - `migrations/006-pr-head-sha.md` is not in the diff.
   - The Auto-merge reconcile (`manage.md:827`) does not mention `openPRs`, but under gap 1 it is
     where the rule is incomplete.
5. CHANGELOG Unreleased entry: **pass** (it exists; its wording is overstated, see findings).
6. Prose only, and no test assertion edited: **pass**. The diff touches only `CHANGELOG.md` and
   `commands/manage.md`, and `commands.lint` exits 0 at the tip (shellcheck ran). Unit and acceptance
   tests were not run: no code changed, so their results cannot change.
7. No INVARIANTS.md regressions: **pass**, see below.

## Invariants

- **Rules agree across agents** (`commands/**`): holds. No other statement in agents, commands,
  pipelines, or references contradicts the new rule. The gap is coverage (gap 1), not a contradiction.
- **Merging stays gated** (`commands/manage.md`): holds. No new `gh pr` create, ready, or merge.
- **Plugin paths stay portable**: holds. No paths were added.

## Chore check

- Nothing the owner sees changes, only what the manager records.
- No test assertion changes.

## Spec-checklist

- CONTEXT.md Key surfaces: the names `checkpoint.json`, `openPRs`, `headSha`, and `rerunTally` match.
- Nothing out of scope is implemented, and no constant was invented.
- No state format change: the key was already optional. The migration item does not apply.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `commands/manage.md:812-813`: the edited lines are 113 and 134 columns long. The surrounding
  paragraph wraps at about 100 (`:808-811`). Re-wrap when this text is touched again.

## Coverage

- Reviewed: the full diff (`CHANGELOG.md`, `commands/manage.md`), `manage.md` run step 0, Batch gate,
  Recorded PR head, Auto-merge, Rebases, and babysit mode, plus the repo-wide grep for `openPRs`,
  `rerunTally`, and "tracked PR".
- Missing files: there is no `REVIEW.md`. No LESSONS.md entry applies (the only one is for
  `scripts/**`). There is no design doc (Milestone `none`).
- `REPO.md` Review checklist:
  - Every diff: there is a CHANGELOG entry, no `REPO.md` field changed, and there are no plugin paths.
  - Engine prompts: each step traces to the manager. The trace is what found gap 1.
- No UI was involved, so the UI inspection did not run.
