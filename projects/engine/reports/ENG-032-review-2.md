# ENG-032 review 2

- Branch: eng-032-prune-merged-openprs, tip a1f905e. Base: origin/main. Full review (after Rework 1 and
  Re-spec 2; review 1 at fa21abd was NEEDS_SPEC).
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Rework 1 required fixes

- Removal moved from step 0.4 into step 0.2 (Merges), next to "Merged → `integrated`"; step 0.4 is back
  to its base wording (`commands/manage.md:649-650`, `:658`; the step 0.4 line is not in the diff):
  landed.
- Recorded PR head: "Never fill it for a merged PR." (`:812`); rewrapped lines are 98 and 101 columns,
  and the paragraph's other lines are 89-100: landed.
- The CHANGELOG entry names run step 0.2 (Merges) (`CHANGELOG.md:5`): landed.

## Acceptance criteria

1. Step 0.2 (Merges) removes a merged PR's `openPRs` entry when its row goes to `integrated`, and names
   `headSha` and `rerunTally`: **pass** (`manage.md:649-650`).
2. Every path that marks a merged PR `integrated` reaches the rule: **pass**.
   - Step 0.2's own detection: the rule is in that sentence.
   - Auto-merge: "reconcile the row per `run` step 0 (Merges)" (`:829`).
   - Babysit: "On GREEN, merge the PR if it qualifies under Auto-merge" (`:871`), which runs the same
     reconcile.
   - Nothing else sets `integrated`. The grep over agents/commands/pipelines/references found only
     the state table row at `:422` ("plan reconcile"), which is base text and does not contradict
     the rule.
3. Step 0.4 has no removal rule of its own: **pass** (`:658`, "Update `checkpoint.json`
   (`lastBaseSha`, `openPRs`)."; unchanged from base).
4. Recorded PR head: **pass**.
   - The fill-once rule names open PRs ("When it is absent for an open PR"), and the new sentence
     "Never fill it for a merged PR." forbids a refill.
   - It no longer claims a merged PR has no entry.
   - The lines are within about 100 columns (max 101).
5. No detection or handling of closed-unmerged PRs: **pass** (none in the diff).
6. Other `openPRs` statements agree, and the migration is unchanged: **pass**.
   - The grep of agents, commands, pipelines, references, templates, scripts, docs, and README finds
     only `pipelines/milestone.md:61` (initial `{}`) and the manage.md Batch gate (`:787`, `:795`),
     Rebases (`:842`), and babysit (`:862-866`) writes. All of them act on open PRs.
   - `migrations/` is not in the diff.
7. CHANGELOG has one Unreleased entry naming run step 0.2 (Merges): **pass**. It claims no more than the
   rule: the removal at the `integrated` transition, and no fill of the head for a merged PR.
8. Prose only, with no test assertion edited: **pass**.
   - The diff touches only `CHANGELOG.md` and `commands/manage.md`.
   - `commands.lint` exits 0 at the tip (shellcheck ran).
   - I did not run unit or acceptance tests: no code or test file changed, so their results cannot
     change.
9. No INVARIANTS.md regressions: **pass** (see below).

## Invariants

- **Rules agree across agents** (`commands/**`): holds. Every statement of when `openPRs` entries are
  written or removed agrees with the new rule. Steps 0.2 and 0.4 no longer split ownership.
- **Merging stays gated** (`commands/manage.md`): holds. No `gh pr ready`, `gh pr merge`, or create
  was added or changed.
- **Plugin paths stay portable**: holds. No paths were added.

## Chore check

Nothing the owner sees changes; only what the manager records in `checkpoint.json` changes. No test
assertion changes.

## Spec-checklist

- The engine-invariants items for `commands/**` were applied: rules agree, merging is gated, and
  plugin paths are portable.
- Naming: `checkpoint.json`, `openPRs`, `headSha`, and `rerunTally` match their existing uses.
- No state format change: the key was already optional. The migration item does not apply.
- Nothing out of scope is implemented, and no invented constant appears.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `CHANGELOG.md:5`: the new entry is a single line of about 200 columns. The entry below it wraps at
  about 100 (`:7-9`), but the entry directly below (`:6`, suite) is also unwrapped, so the file is
  already mixed. Wrap it if the line is touched again.

## Coverage

- Reviewed:
  - the full diff (`CHANGELOG.md`, `commands/manage.md`);
  - in manage.md: run step 0, the state table, On merge, Batch gate, Recorded PR head, Auto-merge,
    Rebases, and babysit mode;
  - a repo-wide grep for `openPRs`, `rerunTally`, `integrated`, and "(Merges)".
- Not present or not applicable:
  - There is no `REVIEW.md`.
  - The only LESSONS.md entry is for `scripts/**`, `migrations/**`, so none applies.
  - There is no design doc (Milestone `none`).
- REPO.md Review checklist:
  - Every diff: the CHANGELOG entry is present, no `REPO.md` field or state format changed, and no
    plugin paths were added.
  - Engine prompts: each step traces to the manager. Rule consistency was checked by the grep above.
- No UI was involved (`commands.preview` is empty), so the UI inspection did not run.
