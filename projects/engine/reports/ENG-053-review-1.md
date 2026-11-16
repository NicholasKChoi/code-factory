# ENG-053 review 1

Verdict: APPROVE
Branch: eng-053-auto-merge-not-qualified-ready-pr-wording, tip fdca080d59cf3f55f08a8cd0cf2913add2ce4762
Base: origin/main f774eafb4949727b376ff1990f361b0b3dd87bbb (merge base). Full review (no delta).

## Blocking findings

none

## Spec gaps

none

## Acceptance criteria

- Auto-merge states a non-qualifying PR keeps its current state, a draft stays a draft, a ready PR stays ready, listed under Needs you with the reason: PASS. commands/manage.md:1067-1068.
- Open-PR pass step 5 states the same rule and does not say a candidate is a draft: PASS. commands/manage.md:801-802 ("keeps its current state (a draft stays a draft, a ready PR stays ready)").
- No statement in commands/ says a declined PR is or becomes a draft; none lets the factory un-draft or merge a non-qualifying PR; conditions and "never un-draft except under Auto-merge" unchanged: PASS. grep for `stays draft|stay draft|remain.* draft|left.* draft` over all *.md (except CHANGELOG) returns nothing; the qualification list (1053-1063), the merge sequence, babysit GREEN (1110), and the Rules line (1142) are untouched by the diff.
- Base reading recorded (prose-only Bug): PASS. Implementer report quotes the base Auto-merge and step 5 sentences at f774eaf (matches the diff's removed lines), the scenario (awaiting_merge, ready PR under humanReviewSignal: undraft, fails a condition), and the changed text. Base prose says "stays draft", which is wrong for a ready PR, so the record is valid.
- CHANGELOG.md `## Unreleased` entry: PASS (CHANGELOG.md:5-7).
- No INVARIANTS.md regressions: PASS (below).

## Invariants touched

- Rules agree across agents: holds. The other statements of what happens to a declined PR (Batch gate step 5 at manage.md:983, babysit GREEN 1110, Chore budget 411, Rules 1142, "maxMergeRisk empty" 1053, babysitter.md:3/21, rebase.md:3) say nothing about the declined PR's draft state that conflicts with the new wording.
- Merging stays gated: holds. No new gh pr create/ready/merge step; the text only says the factory leaves the state unchanged.

## Spec checklist

- Contracts / Naming / Scope: no names, constants, or out-of-scope items introduced.
- Engine invariants: rule agreement checked as above; no REPO.md/template change, so no migration needed; no new gh pr calls; no plugin path references added.

## Doc claims

- CHANGELOG "leaves it in its current state: a draft stays a draft, and a PR already ready for review (an awaiting_merge row under humanReviewSignal: undraft) stays ready. Qualification conditions are unchanged.": true against manage.md at the tip; the diff touches no condition.
- Both reworded manage.md sentences: consistent with the merge sequence (gh pr ready runs only on a qualifying PR) and the "never merge or un-draft" lines.

## Linter

commands.lint run in the scratch: exit 0 (no scripts changed).

## Bot reconciliation

REPO.md has no reviewBot block; skipped.

## Review checklist (REPO.md)

- Every diff: no REPO.md field/format change; no template/state change; no plugin path refs; rule consistency grep done (above); CHANGELOG entry present.
- Engine prompts: no new step, so no new reader/writer or headless concern.
- Scripts, Bot, Hook, Shared code: not touched.

## UI inspection

Not run: commands.preview is empty and the diff has no UI.

## Non-blocking notes

- commands/manage.md:801 (111 chars) and :1067 (109 chars) run past the ~100-column wrap of their own paragraphs (neighbors 93-100); CHANGELOG.md:5 is 121 chars vs ~100-105 for neighboring entries. The file already has many long lines, so this is cosmetic; rewrapping would match the surrounding paragraphs.

## Coverage

Files reviewed: commands/manage.md (diff plus Auto-merge, Batch gate step 5, Open-PR pass, babysit, Rules sections), CHANGELOG.md. Grepped agents/, commands/, pipelines/, references/, docs/ for draft-state statements. Nothing unreviewed.
