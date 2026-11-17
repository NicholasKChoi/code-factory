# ENG-072 review 3

- Branch: eng-072-needs-spec-routing-latest-reports, tip 35d1a7f18912c66a04e6e6f22654d4f79760dc5e
- Base: origin/main fc8d420. Commits on top of it: e1f9ec6, 568b3fa (review 2's tip), and 35d1a7f (Rework 2).
- Mode: full review. I reused review 2's verified results where the code is unchanged. `git diff 568b3fa..35d1a7f` is one line, tests/acceptance/test_next.py:177, in the gaps table. scripts/next.sh, commands/manage.md, references/common.md, CHANGELOG.md, and tests/acceptance/test_manage_next_calls.py are byte-identical to 568b3fa.
- Verdict: **APPROVE**

## Blocking findings

None.

## Rework 2 fixes

1. Row at test_next.py:177 now uses `"ENG-1-2-spec-gate-9.md"`, and `want` is still `"ENG-1-spec-gate-2.md"`: **landed verbatim**. The report-table row at :139 (`ENG-1-2-x-9.md`) is unchanged. The commit touches nothing else.
2. Mutation check recorded: **landed**. Implementer report 3 records the loosened-id mutant failing this row (got `ENG-1-2-spec-gate-9.md`) and the :139 row (got `ENG-1-ticket-10.md`), and the mutation was undone. The scratch tree is clean at the tip.

## Mutants (run by me)

I copied next.sh into a temp project and swapped the `numbered` regex at next.sh:80. I ran next.sh directly on each row's setup; I did not run the test file.

| next.sh:80 pattern | gaps, row :177 setup (want `ENG-1-spec-gate-2.md`) | report, row :139 setup (want `ENG-1-ticket-2.md`) | gaps, old row setup (`ENG-1-2-x-9.md`) |
|---|---|---|---|
| branch (`%s-([a-z][a-z-]*)-(\d+)\.md`) | `ENG-1-spec-gate-2.md` (pass) | `ENG-1-ticket-2.md` (pass) | `ENG-1-spec-gate-2.md` |
| kind reverted to `(.+)` | `ENG-1-spec-gate-2.md` (row passes) | `ENG-1-ticket-10.md` (**row fails**) | `ENG-1-spec-gate-2.md` |
| id loosened, `%s(?:-[^-]+)*?-([a-z][a-z-]*)-(\d+)\.md` | `ENG-1-2-spec-gate-9.md` (**row fails**) | `ENG-1-ticket-10.md` (**row fails**) | `ENG-1-spec-gate-2.md` (old row could not fail) |

- Row :177 now fails under the loosened-id mutant. That is the production change review 2 named for it.
- Row :177 does not fail under the `(.+)` revert, and no `gaps` setup can. `gaps` reads only kinds equal to `spec-gate` or `ticket`. Under `(.+)` with fullmatch, the kind group equals `spec-gate` only for `ENG-1-spec-gate-<n>.md`, which the branch pattern matches the same way. So, for `gaps`, the `(.+)` revert is an equivalent mutant.
- Review 2 assigned the `(.+)` revert to the :139 report row, which does fail on it, as shown above. Every non-equivalent mutant is caught, so this is not a finding.

## Spec gaps

None.

## Acceptance criteria

Criteria 1-4 and 6-12 are unchanged from review 2, which verified each at 568b3fa. The production code and those tests are identical at 35d1a7f.

1. Needs_spec row with a newer ticket report, or with a ticket report and no gate report, picks a forced `run`: **pass** (review 2).
2. Regression sequence over the shared counter: **pass** (review 2). The base failure is recorded in implementer report 1.
3. `report` one-path form: **pass** (review 2). Row :139 is confirmed to fail on both mutants above.
4. `report ... <count>`: **pass** (review 2).
5. `gaps`: **pass**. Review 2's only failure was the "-" prefix row, and it now fails under the loosened-id mutant. The other rows are unchanged.
6. One-argument form, exit codes, and usage errors: **pass** (review 2).
7. `test_manage_next_calls.py`: **pass** (review 2; the file is unchanged).
8. Owner answers fold, failure rules, the Files parallel-set rule, the research count form, and the Re-spec pointer: **pass** (review 2; manage.md is unchanged).
9. No per-kind "next free n" is left: **pass** (review 2).
10. `bash -n` and `shellcheck -S warning`: **pass**. I ran `commands.lint` again at 35d1a7f, rc 0. `commands.acceptance`: **unverified** by me, because review does not run it. The implementer records test_next.py 21 OK.
11. CHANGELOG: **pass**. I reread the entry against the whole `origin/main...HEAD` diff, and every clause still holds:
    - shared counter;
    - `report [count]`, creating nothing;
    - `gaps`;
    - the lowercase-kind rule with the `<id>-2-x-9.md` example;
    - exit 2;
    - the re-gate pick on the order rule. "Re-specced twice between gates" is the ticket-1, gate-1, ticket-2, ticket-3, gate-2 case: a per-kind counter gives 3 > 2, a forced run, and the shared counter gives ticket 4 < gate 5;
    - manage.md report paths, the failed call, and the research count;
    - the owner-answer `gaps` fold;
    - common.md;
    - no renumbering;
    - the new test file.

    The Rework 2 change edits test text only and needs no entry change.
12. No INVARIANTS regressions: **pass**.

## Invariants touched

The delta is one test row and touches no invariant. Review 2's results stand:

- Merging stays gated: holds.
- Rules agree across agents: holds.
- Plugin paths stay portable: holds.
- State upgrades are never skipped: not touched.

## Tests across the whole branch

`git diff origin/main...HEAD -- tests/` differs from review 2's view only at :177. No test was deleted or weakened. The pre-existing needs_spec tests keep their assertions; only their fixture names were renumbered, as review 2 found.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no UI.

## Non-blocking notes

Review 2's notes still stand:

- The count check accepts any length of digits.
- The `"extra argument to the pick form": ("",)` label.
- tech-lead's stale-body `<k>` wording.

## Coverage

- Reviewed:
  - the delta `568b3fa..35d1a7f`;
  - the whole `origin/main...HEAD` diff stat;
  - CHANGELOG.md against the whole diff;
  - the test_next.py gaps and report tables.
- Ran:
  - `commands.lint` (rc 0);
  - a next.sh probe on the branch pattern and two mutants, over three setups.
- Not run:
  - `commands.acceptance` and the test files (review does not run them);
  - the UI inspection (no preview);
  - the review bot (not configured);
  - LSP (not available).
- REPO.md Review checklist: I applied Every diff, Engine prompts, and Scripts in review 2. The delta touches only a test file. No REPO.md field or state format changed.
