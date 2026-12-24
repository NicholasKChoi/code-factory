# ENG-316 review 11 (delta: aa87d745..c6db7689, Rework 2)

Delta mode. Review-8 approved 9fd519fc, acceptance-test passed aa87d745, and the babysitter bounced aa87d745 in Rework 2 with a test-only fix. Reviewed `git diff aa87d745..HEAD`: one commit (c6db7689) that changes only `tests/acceptance/test_simplify_proof.py` (+4/-1). I also read the branch-wide test diff (`git diff origin/main...HEAD -- tests/`) against the Bar. The `test_gate.py` changes are the same as at the tips review-8 and acceptance-test cleared.

## Rework 2 Required fix

- [x] tests/acceptance/test_simplify_proof.py:182: landed as directed.
  - The `scripts/simplify-proof.py` docstring is unchanged from the ticketed wording (`:24`, "only rebased onto the new tip of the branch its brief line names").
  - The test builds the expected header from the archived `.sh` header, applies the name change, then applies one named substitution (`old_line = "only rebased onto the new tip below it"` -> the new wording, `:182-183`). It then compares the whole docstring with `assertEqual(doc, want)` (`:185`), so every other header line is still checked against the archive.
  - If the archive ever stops holding `old_line`, the replace does nothing and the assertion fails loudly, so it cannot pass silently.
  - The mutation record in implementer-10 has an item row for `:185` and two claim rows: wording break `names` -> `names it`, and `Exits: 0 pass;` -> `Exits: 1 pass;` for the claim that "every other line still equals the archive". Each fails on `:185`, the item's own assertion.
  - The change touches no other file.

## Blocking findings

None.

## Acceptance criteria

The delta re-checks only Rework 2. No criterion is tagged `(rework 2)`, and criteria 1-5 (`respec 1`) were cleared at 9fd519fc/aa87d745 and are untouched by this delta.

1. pass (unchanged since review-8): `test_gate.py` `test_high_batch_launches_simplify_with_the_members_bottom_up`.
2. pass (unchanged): `test_base_is_the_member_depended_on_not_the_one_below`.
3. pass (unchanged): `test_independent_members_carry_no_base`.
4. pass (unchanged): `test_missing_proof_relaunches_once_then_stops`.
5. pass (unchanged since review-8; the prose is not in this delta).
6. pass: the delta edits one pre-existing test, `HeaderTest.test_docstring_is_the_archived_sh_header_with_the_name_changed`. Rework 2's Required fixes allow that edit, and implementer-10 lists it. Its expected value gains only the one named substitution.
7. pass: no invariant touched by a test-only delta.

## Invariants touched

- Rules agree across agents; Merging stays gated; Plugin paths stay portable: this delta (a test file) does not touch any of them. They hold as at review-8.

## Mutation record check

`mutation-items.py check --skip-hash <scratch> origin/main ENG-316-implementer-5.md ENG-316-implementer-7.md ENG-316-implementer-10.md` printed nothing. I used `--skip-hash` because acceptance-test-9 exists. I passed no `--skip-item`: the acceptance-test-owned test (`test_gate.py:228` `test_relaunch_of_both_members_keeps_the_upper_members_base`) has item rows anyway, so the check passed without excluding it.

## Lint

`commands.lint` ran in the review scratch and exited 0: `bash -n`, `py_compile`, shellcheck, `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), and `migration-check`.

## Bot reconciliation

`REPO.md` has no `reviewBot` block; the section is skipped.

## UI inspection

Not run: the diff changes no UI.

## Non-blocking notes

- The test name `..._with_the_name_changed` no longer mentions the reworded usage line. The name's claim (archive header plus the name change) is still checked, so this is not a false claim. A rename such as `..._with_the_name_and_rebase_line_changed` would read more accurately.
- To confirm the CI failure was fixed, I ran `test_simplify_proof.py` alone once in the review scratch (17 OK). The review gate does not normally run acceptance modules, so that run is disclosed here; the verdict does not rest on it.
- implementer-10 records different `tree-record.py` hashes before and after its mutation scratch. It explains this as deleting a dead `count` assertion in the task checkout between the two records, before the copy. The final committed test matches what the scratch ran, by its account.

## Coverage

- Files reviewed: `tests/acceptance/test_simplify_proof.py` (delta), `scripts/simplify-proof.py` header (the text the test compares against), and the branch-wide `tests/` diff.
- The repo review checklist was not re-applied beyond the test file, since the delta touches nothing else.

## Verdict
verdict: APPROVE
tip: c6db768941cec73ee949f9f19b0778273405ee66
