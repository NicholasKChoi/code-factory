# ENG-221 review 4

- Branch eng-221-review-bar-reachable-input, tip 4009c6957e2919e28726f399b525ebd0d30b7083, base origin/main (full review, first review of this ticket).
- Diff: `agents/review.md` only, +4/-2 in the `## Bar` paragraph on reproduced defects (lines 195-200).

## Blocking findings

None.

## Acceptance criteria

1. pass - `agents/review.md:197-199` now says "The input must be one production code can reach (a caller or data source reachable in production, as the tech-lead's producer rule defines it); a defect you reproduce only with an input no production code can produce is a non-blocking note."
2. pass - The other statements survive: blocking `correctness` finding when no criterion names the case (195-196), the `criterion: new:` fix direction (197), and the note for untouched code or an unreproduced suspicion (199-200). "only" became "also" because the list of note cases grew from two to three; the exclusivity still holds through the enumeration. The new sentence points at `agents/tech-lead.md:58-60` (producer: "a caller or data source reachable in production") with the same parenthetical wording and does not restate the test-is-not-a-producer clause or the file-and-symbol citation requirement, so it agrees without restating at length.
3. pass - `git diff --name-only origin/main...HEAD` lists only `agents/review.md`; no script, test, or other agent file changed; no test assertion changed. `commands.lint` passes.
4. pass - see Invariants.

## Invariants touched

- Rules agree across agents: holds. Grepped `agents/ commands/ pipelines/ references/ docs/ README.md` for "producer", "reproduce", "reachable", and "non-blocking note": the only statements of the rule are `agents/review.md:195-200` and `agents/tech-lead.md:58-66` (and its Review focus line 81), and they now agree. `commands/manage.md:947` (non-blocking notes not routed into rework) is unaffected.
- Merging stays gated: holds; no gh call added.
- Plugin paths stay portable: holds; no path added.
- State upgrades are never skipped / No owner answer is lost: paths not touched.

spec-checklist: all Engine invariants items for `agents/**` checked as above; Contracts, Scope, and Naming items have nothing to bite on (no names, keys, or constants added; nothing out of scope in CONTEXT.md, PROJECT.md, or the ticket implemented).

## Chore check

No script, code, or test changed; no pre-existing assertion changed. The change is prompt prose the ticket scopes; acceptance-test does not run.

## Mutation record

`mutation-items.sh <scratch> origin/main` prints `at 4009c695... e3b0c44298fc1c14` and no items (the empty-set hash). The implementer report quotes no hash and records "Not applicable"; with zero items there is nothing to check row by row and no record that can be stale.

## Lint

`commands.lint` run in the scratch through run.sh: bash -n, py_compile, shellcheck, test_allow_coverage (19 tests OK), migration-check: all pass, no issues.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

- The commit subject uses `docs:` for a ticket typed Chore; recent `main` commits of agent-prose changes use `chore:`. Squash merge may rename it; no material impact.
- `agents/review.md:197-199`: the reachability limit sits in the correctness paragraph; the earlier Bar sentence (line 191-193) makes invariant violations, write-path swallowed errors, lock leaks, and races blocking on one occurrence. A reader could ask whether a race reproduced only with an unreachable input is still blocking. tech-lead scopes its rule to "the correctness flag only" too, so the two agree; a later ticket could say so explicitly if it ever comes up.

## Coverage

Reviewed: `agents/review.md` (Bar section in full), `agents/tech-lead.md` producer rule (lines 50-81), the ticket, implementer report 3, INVARIANTS.md, spec-checklist.md, LESSONS.md (no entry's Paths matches a prose-only `agents/**` change except the script-contract lesson, which does not apply: no script or script call added), CONTEXT.md and PROJECT.md Out of scope, REPO.md Review checklist (Every diff and Engine prompts: no new step, no new input, no REPO.md field change). No REVIEW.md in the repo. Nothing left unreviewed.

## Verdict
verdict: APPROVE
tip: 4009c6957e2919e28726f399b525ebd0d30b7083
