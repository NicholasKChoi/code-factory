# ENG-193 review 15 (delta, Rework 1)

Branch `eng-193-no-env-skip-in-acceptance-specs`, tip 2c68557c034c517969ee94c25134b8858934ed98. Delta reviewed:
`git diff 17e0b8e5..HEAD` (one commit, 2c68557, one added sentence in `agents/suite.md` step 3), plus the new
implementer record `reports/ENG-193-implementer-14.md` against the Required fix of review 13. Base origin/main = 691e4308.

## Blocking findings

None.

## Required fix of review 13

- reports/ENG-193-implementer-12.md:23-27 (record) - landed in `reports/ENG-193-implementer-14.md`. Checked each quote
  against `git show 691e4308:<file>` and the tip:
  - `agents/implementer.md` base (691e4308 lines 82-87) quoted with the "that spec is a blocker: report it as `blocked`
    for that spec, never skip it silently" sentence, plus a line on why it does not decide a skipped result (it covers a
    spec that cannot run, not a run that skipped, and runs setup apart from the spec). Changed lines 83-93 quoted; they
    match the tip.
  - `references/common.md` base Processes ("runs `commands.acceptanceSetup` when set, then that file alone under
    `timeout`") and base mutation step 3 ("and `commands.acceptanceSetup` when set and an acceptance spec is under
    check") quoted and match base; changed Processes 141-143, Tests 198-203, and mutation step 3 231-235 quoted and match
    the tip.
  - suite.md and acceptance-test.md quotes kept, and the suite quote now includes the new step 3 sentence.
  The record now discriminates for all four files. Criterion 2's record requirement passes.

## Delta change: agents/suite.md:25

Added: "The setup runs with the unit command even when `commands.codegen` is empty." Correct against step 3's own
template (`<setup> && <codegen> && <unit>`) and step 4 ("in the command step 3 describes"); it closes the literal-reader
gap noted in review 13. It contradicts nothing in suite.md Report back or common.md. The implementer's Doc claim for it
holds. The Required fix said "No branch change"; this edit is the review-13 non-blocking note's own suggestion, touches
nothing else, and does not change any criterion's verdict, so it is accepted.

## Acceptance criteria

Delta mode: no criterion is tagged `(rework 1)`. Carried from review 13 with the delta checked:
1. common.md Tests rule - pass (unchanged).
2. Setup-caused skip scenario - pass (prose unchanged; record now complete, above).
3. Unexplained skip - pass (unchanged).
4. Permitted skip - pass (unchanged).
5. Setup exports reach the tests - pass; suite step 3 now also says so outright when codegen is empty.
6. `commands.shellSetup` wording and one suite BLOCKER bullet - pass (unchanged).
7. Every statement of the rule agrees - pass; the added sentence agrees with acceptance-test.md, implementer.md, common.md.
8. Pre-existing tests and lint - pass; `acceptance` unverified (review runs none; no test file in the range).
9. No invariant regressions - pass.

## Invariants touched

- Rules agree across agents - holds; the added suite sentence restates the one-`run.sh`, setup-first rule the other three files state.
- Others (merging gated, plugin paths, owner answers, state upgrades) - not touched by the delta.

## Mutation record

`mutation-items.sh <scratch> origin/main` prints `at 2c68557c... e3b0c44298fc1c14` with no items: no test file in the
range, so no row is owed and no hash comparison finding (implementer 14 says none apply).

## Linter

`commands.lint` via run.sh in the scratch: exit 0.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- None new. Review 13's note on references/common.md:198-203 (shellSetup vs Tooling gaps) stands as acceptable.

## Coverage

Delta diff 17e0b8e5..2c68557 (agents/suite.md), suite.md steps 2-4 in context, implementer report 14 quotes checked
against base 691e4308 and the tip for all four files. Test-path diff over the whole branch: none. No UI; inspection not
applicable. REPO.md Review checklist Every diff and Engine prompts applied to the delta; nothing else touched.

## Verdict
verdict: APPROVE
tip: 2c68557c034c517969ee94c25134b8858934ed98
