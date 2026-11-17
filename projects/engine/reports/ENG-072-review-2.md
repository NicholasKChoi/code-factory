# ENG-072 review 2

- Branch: eng-072-needs-spec-routing-latest-reports, tip 568b3fa9dc59b158627da2392a39bc78f07e39b6
- Base: origin/main fc8d420. The branch contains it (`git merge-base --is-ancestor origin/main HEAD` holds). The branch has two commits on top of it: e1f9ec6 (the rebased form of 6f718ae, review 1's tip) and 568b3fa (this rework). The e1f9ec6 the implementer cited is that rebased first commit, not a base. No discrepancy.
- Mode: full review, as the caller asked (Rework 1, Re-spec 4)
- Verdict: **REQUEST CHANGES** (one blocking `test` finding)

## Blocking findings

1. `tests/acceptance/test_next.py:177` - test - **the gaps-table row "longer id with the id as a - prefix" cannot fail.**
   - The row puts `ENG-1-2-x-9.md` next to `ENG-1-spec-gate-2.md` and expects `gaps ENG-1` to print `ENG-1-spec-gate-2.md`.
   - `gaps` reads only reports whose kind is exactly `spec-gate` or `ticket` (`latest`, next.sh:91). `ENG-1-2-x-9.md` parses to kind `2-x` (old `(.+)` group) or `x` (any looser id match), so no change to next.sh makes it reach `gaps`.
   - I checked by hand:
     - With the kind group reverted to `(.+)`, `gaps` still prints `ENG-1-spec-gate-2.md`. This matches the implementer's disclosure.
     - With the id match loosened to accept extra segments, `r"%s(?:-[^-]+)*?-([a-z][a-z-]*)-(\d+)\.md"` at next.sh:80, `gaps` still prints `ENG-1-spec-gate-2.md` when only `ENG-1-2-x-9.md` is present.
   - Under the Bar, a test that cannot fail is blocking, even when the ticket prescribes it. A setup that can fail exists, so this is the implementer's to fix, not a spec gap.
   - Direction: in the gaps table row at test_next.py:177, replace `"ENG-1-2-x-9.md"` with `"ENG-1-2-spec-gate-9.md"`. That is still a longer id with `ENG-1` as a `-` prefix (Scope: "a longer id that has `<id>` as a `-` prefix"), and it is the one kind `gaps` reads. Keep `want` as `"ENG-1-spec-gate-2.md"`.
     - Production change it fails on: next.sh:80, the `numbered` pattern loosened to admit a longer id, `r"%s(?:-[^-]+)*?-([a-z][a-z-]*)-(\d+)\.md"`.
     - Precondition: the longer id's gate `n` (9) is above the id's own gate `n` (2).
     - Before the break, `gaps ENG-1` prints `.../ENG-1-spec-gate-2.md`. After it, it prints `.../ENG-1-2-spec-gate-9.md`. I ran both.
     - Leave the report-table row at test_next.py:139 (`ENG-1-2-x-9.md`) as it is. It fails on the `(.+)` revert (implementer mutation table) and on the loosened id: the loosened id gives `n` 10.
     - Mutation-check the new row and record the result.

## Spec gaps

None.

## Acceptance criteria

1. Needs_spec row with a newer ticket report, or with a ticket report and no gate report, picks `run` forced and names the row: **pass**. See `awaits_gate` (next.sh:94-97), `test_respecced_needs_spec_row_forces_run`, and `test_needs_spec_row_with_ticket_report_and_no_gate_forces_run`.
2. Regression sequence with every path from `report`: **pass**. `test_shared_counter_sequence_routes_pick_and_gaps_together` runs ticket-1, ticket-2 (run), spec-gate-3 (continue, gaps prints it), and ticket-4 (run, forced). A per-kind counter fails the `spec-gate-3` assertion. Base failure: recorded in implementer report 1 at f5133df. The implementer argues the same failure holds at fc8d420, because next.sh and manage.md are unchanged between f5133df and fc8d420. I confirmed that: the diff from origin/main touches no next.sh line outside the branch's own change.
3. `report` one-path form: **pass**. The table at test_next.py:129-146 covers per-kind counting, a string compare (9/10), a bare prefix (ENG-10), no-tail names (rca, drive), and the `-` prefix (`ENG-1-2-x-9.md`). It also asserts the listing is unchanged. `test_report_creates_no_reports_dir` checks its own precondition. Hand run: with ticket-1, spec-gate-4, `ENG-1-2-x-9.md`, `ENG-1-ENG-3-simplify-12.md`, `ENG-1-Review-20.md`, and `ENG-1-rca.md` present, `report ENG-1 research` prints `ENG-1-research-5.md`, so all four foreign or invalid names are ignored.
4. `report ... 3`: **pass**. `test_report_count_prints_consecutive_paths_from_the_one_path_n` checks that the first path equals the one-path form at `n` 5 (non-trivial), then 6 and 7, and that no file is created. It fails if the count is ignored, an `n` repeats, or an `n` is skipped (implementer mutation table; I confirmed by reading). Counts 0, -1, and abc are rows in `test_usage_errors_exit_2_with_empty_stdout`.
   - Hand run of the digits-only rule:
     - Exit 2 with a stderr message and empty stdout for `0`, `00`, `-1`, `+2`, ` 2`, `2 `, `2.0`, `abc`, an empty string, `2\n3`, fullwidth `３`, and Arabic-Indic `٣`.
     - `007` is accepted as 7 (`^0*[1-9][0-9]*$` then `int()`), which is still a positive integer.
     - `1` prints one path.
5. `gaps`: **pass**, apart from finding 1. The table covers a newer ticket report, the latest of two gates (9/10), another id, rca/drive names, and the `-` prefix row (finding 1). The sequence test asserts "exactly one" at each step.
6. One-argument form, exit codes, and usage errors: **pass**.
   - Hand run: the pick form prints three lines with rc 0, and a missing argument exits 1 (test). `""`, `extra`, `bogus a b`, `gaps ENG-1 x`, `report ENG-1 research 2 x`, `report "" ticket`, `report ENG-1 ""`, and `report ENG-1 a/b` each exit 2 with stderr output and empty stdout.
   - Each case in the criterion has a row.
   - The "extra argument to the pick form" row uses `""`, which hits the `:2` arm. A non-empty extra is the same code path as "unknown subcommand".
   - The three existing needs_spec cases keep their assertions; only fixture names were renumbered.
7. `test_manage_next_calls.py`: **pass**. I imported its `sections`/`missing` in a probe script (I did not run the test file), applied each deletion to `commands/manage.md`, and checked the result. Each removal names exactly its own item, and the baseline is `[]`:
   - the three adjusted anchors: the Files one-path call (`` ...report <id> <agent>` prints ``), "do not launch those agents", and the research call without ` <launches>`;
   - the Files count-form call;
   - the Files k-th rule;
   - the research k-th rule.
   Each anchor occurs exactly once. The count-form and one-path anchors do not overlap. `test_an_item_moved_to_another_section_is_missing` keeps the section scoping honest.
8. Owner answers fold, failure rules, Files parallel-set rule, research count form, and the Re-spec pointer: **pass**.
   - Files (manage.md:157-170): one count-form call per same-id, same-agent parallel set, the k-th path to the k-th launch, and "fewer paths than the launches it serves" means no launch, an `issue:`, and no hand-picked `n`.
   - Owner questions (manage.md:376-384): one call per ticket or milestone id, with `<launches>` defined as "the number of research agents you launch for that id", which is the number of launches actually made. The k-th path goes to the k-th research launch, and a failed call stops every launch of that set.
   - Owner answers (manage.md:481-489) and the Re-spec route (690-691): unchanged since review 1, and both pass.
9. No per-kind "next free n" left: **pass**. A grep of agents/, commands/, pipelines/, and references/ finds only tech-lead's `stale-body-<k>`, which the ticket excludes. The next.sh header, the regate comment, and the Mode next parenthetical all state the shared counter. agents/debugger.md:75 defers to common.md Reports, which is consistent.
10. `bash -n`, `shellcheck -S warning`: **pass**. `commands.lint` returns rc 0 with shellcheck present, and `shellcheck -S style scripts/next.sh` is clean. `commands.acceptance`: **unverified** by me, because review does not run it. The implementer records 337 OK.
11. CHANGELOG: **pass**. I read the whole entry against the whole `origin/main...HEAD` diff, and every clause holds:
    - shared counter;
    - `report [count]` with consecutive `n`, creating nothing;
    - `gaps`;
    - the lowercase-kind name rule, with the `<id>-2-x-9.md` example;
    - exit 2 on bad arguments;
    - the re-gate pick on the same order rule;
    - manage.md report paths, failed call, and research count;
    - the owner-answer `gaps` fold and failed call;
    - common.md;
    - no renumbering;
    - the new test file.
    It claims nothing the diff does not do.
12. No INVARIANTS regressions: **pass**. See below.

## Invariants touched

- **Merging stays gated**: holds. No gh/PR call is added.
- **Rules agree across agents**: holds.
  - Files, Owner questions, the Batch gate simplify path, Mode next, and common.md Reports state one counter and one fallback.
  - The Files exception names the Owner questions research launches as the parallel set, and Owner questions applies it.
  - agents/research.md and agents/debugger.md state no `n` rule of their own.
- **Plugin paths stay portable**: holds. All new calls use `${CLAUDE_PLUGIN_ROOT}/scripts/next.sh`. allow.sh's `next.sh *` rule (ENG-073, in base) covers the count argument.
- **State upgrades are never skipped**: not touched. Names and layout are unchanged.

## Specific checks requested

- **Count form**: consecutive paths, digits-only, and every exit 2 case are verified (criteria 4 and 6 above).
- **Narrowed kind regex**: `r"%s-([a-z][a-z-]*)-(\d+)\.md"` with fullmatch (next.sh:80). It ignores `ENG-1-2-x-9.md`, `ENG-1-ENG-3-simplify-12.md`, and an uppercase kind. Every agent name in agents/ and `stale-body` fit it.
- **manage.md research text**: the k-th path goes to the k-th launch, and the count is the number of launches made for that id (criterion 8).
- **Three adjusted test anchors**: each still fails when its item is removed (criterion 7).
- **Gaps-table row limitation**: confirmed. The row cannot fail, and a fix exists (finding 1).
- **CHANGELOG**: the whole entry matches the whole diff (criterion 11).
- **drive-loop.sh and the one-argument form**: drive-loop.sh is unchanged (no diff; it calls only `next.sh "$project"` at :179). In the one-argument form, discovery.sh and board.py still run when there is no subcommand, `"${@:2}"` passes nothing, and the pick logic is unchanged apart from `last` becoming `awaits_gate`, which review 1 checked as equivalent on legal names.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no UI.

## Non-blocking notes

- next.sh:39-40: the count check accepts any length of digits, so `report id agent 99999999999` would print paths for a very long time. Only the manager calls it, with a small count. Not material.
- The test_next.py `"extra argument to the pick form": ("",)` label reads as a non-empty extra. The row is correct (it pins the `:2` arm); a label such as "empty second argument" would read truer.
- Review 1's notes still stand: tech-lead's stale-body `<k>` wording, and the discovery path in the Files launch line.

## Coverage

- Reviewed in full (`origin/main...HEAD`): scripts/next.sh, commands/manage.md, references/common.md, CHANGELOG.md, tests/acceptance/test_next.py, and tests/acceptance/test_manage_next_calls.py.
- Read for callers and agreement: scripts/drive-loop.sh, agents/debugger.md, agents/research.md, agents/tech-lead.md, and pipelines/discovery.md.
- Ran:
  - `commands.lint` (rc 0);
  - `shellcheck -S style` on next.sh;
  - a next.sh probe over every form and the bad-count inputs;
  - two next.sh mutants (kind `(.+)`, loosened id) against the `gaps` and `report` setups;
  - a manage.md deletion probe through the test module's helpers.
- Not run: `commands.acceptance` and the test files themselves (review does not run them), the UI inspection (no preview), and the review bot (not configured). There was no LSP.
- REPO.md Review checklist: Every diff, Engine prompts, and Scripts were applied. No destructive step was added. No REPO.md field or state format changed.
