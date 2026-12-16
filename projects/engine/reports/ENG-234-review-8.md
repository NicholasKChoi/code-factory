# ENG-234 review 8

- Ticket: ENG-234 (Bug, risk high), standalone, base `origin/main` at `b191f7d`.
- Branch `eng-234-merge-retry-milestone-prs`, tip reviewed `ea46bb42b5cbabc0102c1481cd9f72955c3f65e2` (3 commits). Full review, not delta.
- Scratch: `worktrees/review-eng-234-merge-retry-milestone-prs`.

## Blocking findings

1. `commands/manage.md:1485` - contract (text) - The diff changed the open-PR pass's step 3 line to "Launch no babysitter, no agent but step 4's, and run no gate from this pass." That contradicts step 1 of the same pass (`manage.md:1442`), which runs `run` step 0, 0.1 to 0.5, "exactly as `run` does it". Step 0.2's reconcile Rebases caller launches `code-factory:rebase` (headSha absent, a conflict, a base mismatch, or Bookkeeping after exit 0, `manage.md:1988`, `:2078-2085`). Step 0.5's base-behind caller launches it on exit 3 and in the merge form (`manage.md:2031`, `:2041`). At the base, this line restricted only babysitters and gates. A manager that follows the new line literally skips step 1's rebase-agent launches in the retro pass, so a conflicting stack or base-behind PR is left unresolved. That breaks the "Rules agree across agents" invariant.
   - Direction: replace the sentence verbatim with "Launch no babysitter, no agent but in steps 1 and 4, and run no gate in this pass."
   - Facts kept: no babysitter; no gate; step 4's (Rebases Auto-merge caller) agent launches are allowed; the scope is this pass. The changed fact: step 1's reconcile launches are allowed too.
   - This adds 6 bytes, so `manage.md` goes to 175132, still under its base size of 175139 (criterion 11).
2. `tests/acceptance/test_load_budget.py:8` - test - Once finding 1 is applied, `manage.md` is 6 bytes above `MANAGE_LIMIT = 175126`, so `test_load_budget` fails.
   - Direction: set `MANAGE_LIMIT` to the file's new byte size (`wc -c commands/manage.md`, 175132 with the text above). That is still below the base limit of 175146, so it lowers the limit relative to the base, as the ticket's byte-budget bullet requires.

## Acceptance criteria

1. pass - Unconsidered milestone row fires only with `maxMergeRisk` set. Covered by `test_next.py:808` `test_unconsidered_milestone_row_fires_only_with_max_merge_risk_set`, which asserts `merge` + `#232 unconsidered`, then non-merge after `risk("")`. The base run is recorded failing at `:811` (`continue` != `merge`), the assertion that names the bug. The "absent" form of `maxMergeRisk` is not exercised here, but the criterion's "empty or absent" is met by the empty case. Pre-existing tests cover a REPO.md with no `maxMergeRisk`.
2. pass - The firing table (`:563`) and the non-firing table (`:595`) each run every row for milestone `none` and `M1` (`itertools.product`). The old "milestone row" non-firing row was removed, as Scope directs. Breaks in both directions are recorded (none-only filter; milestone rows always fire).
3. pass - The `then:` table (`:729`) runs plain and lean rows for `M1`.
4. pass - The non-firing table's `needs_spec row`, `integrated row`, `pr cell with a #`, and `pr cell 0` rows run for `M1`. `merge_candidates` keeps the status filter and the `[1-9][0-9]*` pr check (`next.py:268-273`).
5. pass - `test_depends_on_holds_a_child_back_until_its_parent_row_is_integrated` covers:
   - the parent named and the child not;
   - the pick still not `merge` once the parent stops firing;
   - the child named after the parent turns `integrated`.

   `test_a_depends_on_id_with_no_graph_row_holds_nothing_back` covers the missing id. Breaks recorded: check dropped, inverted, held regardless of status.
6. pass - `test_candidates_prints_open_prs_of_every_milestone_in_row_order` (`:835`) covers:
   - empty output with exit 0;
   - both milestones in row order;
   - a `checks-failed` row with `maxMergeRisk` empty;
   - hold-back and release;
   - a missing id.

   The usage table row `extra argument to candidates` covers exit 2 with empty stdout. `test_candidates_graph_error_exits_1_with_empty_stdout` covers exit 1. The base has no subcommand, so these fail there.
7. pass - `test_merge_rule_and_candidates_select_the_same_rows` (`:856`) compares the set on `why:` with the `candidates` set over three states: milestone rows, `dependsOn` parents both open and integrated, and mixed statuses. A precondition assertion (`:873`) checks that the list is non-empty and proper. Both paths call the single `merge_candidates` helper (`next.py:295`, `:542`).
8. pass - `test_a_pr_not_based_on_base_branch_is_declined_before_ready` covers:
   - rows: parent's branch, read fails, no `baseBranch`, empty `baseBranch`, indented, no REPO.md;
   - on each row: exit 3, the exact decline line naming both branches, only the `pr view` calls (no ready, no merge), and no body file.

   The existing `MergeRunTest` assertions are unchanged; `calls_args` filters only the new read, and `all_calls_args` checks that read in the new tests. The base run is recorded failing at `test_merge.py:138` (exit 0, merged).
9. pass - `test_next_property.py` `oracle` drops the `ms == "none"` restriction. `NextModelExampleTest` (runs without hypothesis) has a blocked record plus an `M1` `in_review` row and expects `merge`.
10. pass except for finding 1. I read every Scope site in `manage.md`:
    - Mode `next` merge bullet (`:1146`);
    - Mode `merge` opening and steps 1, 3, and 4 (`:1274`, `:1302-1313`);
    - the drive paragraph (`:1355-1358`);
    - open-PR pass candidates (`:1432-1436`), stack bullet (`:1463`), and step 4 (`:1486-1489`);
    - Auto-merge callers (`:1823`), step list (`:1851`), and exit 0 (`:1854-1857`);
    - `merge-failed` bullet (`:1932`);
    - Babysitting step (`:2100-2101`).

    I also read `docs/guide.md:494-495` and `:509-510`, and `pipelines/retro.md:11`. A grep of `README.md`, `agents/`, `references/`, `commands/`, `docs/`, `pipelines/`, and the headers of `next.sh`, `drive-loop.sh`, and `run-pass.py` finds no remaining claim that a milestone PR is never a candidate, or that the retry covers only standalone or docs PRs. The remaining "standalone or docs PR" matches are the base-behind statements Scope keeps (`agents/rebase.md:3,26,31`, `manage.md:985,1355,1960,2095`, `docs/guide.md:151,300`). Behind PRs 0.5 and the `UNKNOWN` rule in 0.4 stay `milestone=none`. The defect is the new step 3 agent restriction (finding 1).
11. pass now (175126 <= 175139, and `MANAGE_LIMIT` equals 175126). After finding 1, it must hold at the new size (finding 2).
12. No INVARIANTS.md regressions: fails on "Rules agree across agents" (finding 1); the others hold (below).

## Invariants touched

- Merging stays gated: holds.
  - `merge.sh` adds one `gh pr view` read and a refusal before `gh pr ready`.
  - Milestone PRs reach a merge only through Auto-merge (the open-PR pass and Mode `merge`, which call `merge.sh run`).
  - No new `gh pr create`, `ready`, or `merge` call.
- Rules agree across agents: violated at `manage.md:1485` (finding 1). Every other edited statement agrees with `next.py`, `merge.sh`, and the other sites.
- Plugin paths stay portable: holds. The new call is `bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" candidates`.
- State upgrades are never skipped: not touched. `baseBranch` is only read, and no field or format changed.

## Contract and mutation record

- `spec-checklist.md`: Key surfaces names are unchanged. Nothing out of scope is implemented. No invented constant. Names state intent (`merge_candidates`, `graph_rows`, `candidates`). The rule-consistency item fails (finding 1). No new gh ready or merge path. `${CLAUDE_PLUGIN_ROOT}` is used.
- Scope and Out of scope: the "Behind PRs" selection, `declines.py`, the babysitter wording, the `RULES` order, and the decline classes are untouched.
- Pre-existing test edits: each one is listed with its Scope rule in implementer-7, and each matches the ticket.
- Mutation record: `mutation-items.sh <scratch> origin/main` prints `at ea46bb42... d97f1b7d0eb18bc9`, which equals the final hash quoted in implementer-7. Every printed item has a row whose failing `file:line` is the item's own assertion, or the item's own helper assertion (`:539`/`:541` via `assert_merge`, `:805` via `candidates()`). Every name claim of the new tests has a claim row with a matching assertion. The two follow-up commits changed only `test_next.py:856` and later, and the breaks for those rows were re-run at `ea46bb4`.
- Bug record: both regression tests are recorded failing at base `b191f7d` on the assertions that name the bug. The fix lands at the causes the Context names: the `read_graph` filter and the manage.md candidate prose, plus the `merge.sh` guard.

## Lint

`commands.lint` (shellcheck present at `/usr/bin/shellcheck`) exits 0, with no findings.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this step was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff changes no browser UI.

## Non-blocking notes

- `manage.md:1917`: the `<reason>` paragraph still defines `merge-failed` as a merge, its `gh pr ready`, or a failed preparation. It does not mention the new base check, while the bullet at `:1932` now does. The manager classifies the decline by `merge.sh run` exit 3, so routing is unaffected. If it is worth the bytes, add "base check" there in a later edit.
- `merge_candidates` holds a row back while any `dependsOn` row is not `integrated`, including `superseded`, `discarded`, or `blocked` parents. Such a child, standalone ones included (they were never held back before), is never retried by the `merge` rule and is never on the `candidates` list until the graph changes. The ticket specifies exactly this rule; flag it for a later spec if it bites.
- `docs/guide.md:494` says "with every PR below it merged", while the code requires every `dependsOn` graph row to be `integrated`, PR or not. The two differ only for an open child whose dependency row has no PR, which the stacking flow should not produce.
- `next.py:30`: the edited header line runs to about 117 characters, while the nearby lines wrap at about 100.
- `test_next.py:839-840` runs `next.sh ... candidates` by hand instead of the `candidates()` helper (`:803`) to check empty output. `self.assertEqual(self.candidates(), [])` would read the same.
- Pre-existing, not in this diff: open-PR pass step 1's reconcile Rebases caller is a direct caller of the babysitting step (`manage.md:1989`), which can start babysitting, while step 3's line forbids a babysitter in this pass.

## Coverage

- Files reviewed:
  - full diff of `scripts/next.py`, `scripts/merge.sh`, `tests/acceptance/test_next.py`, `test_next_property.py`, `test_merge.py`, and `test_load_budget.py`;
  - `commands/manage.md`: Mode `next` bullet, Mode `merge`, Mode `drive`, the open-PR pass, Batch gate step 5, Auto-merge, Decline line, Rebases, and the babysit GREEN section;
  - the `docs/guide.md` and `pipelines/retro.md` edits.
- Siblings compared:
  - `scripts/rebase.sh:117-120` (REPO.md read via `$project/../..`; `merge.sh` resolves the same path);
  - `scripts/merge-message.sh:90` and `merge.sh:75-91` (python heredoc with `sys.path.insert`);
  - the existing `MergePickTest` table style.
- REPO.md Review checklist: I applied Every diff, Engine prompts, and Scripts. Bot, Hook, and Shared code do not apply.
- Not run, per instructions: the acceptance files. I judged them by reading them and by the implementer's run and mutation record.

## Required fixes

- [ ] commands/manage.md:1485 - (text) Replace "Launch no babysitter, no agent but step 4's, and run no gate from this pass." with "Launch no babysitter, no agent but in steps 1 and 4, and run no gate in this pass."
- [ ] tests/acceptance/test_load_budget.py:8 - Set `MANAGE_LIMIT` to the byte size of `commands/manage.md` after the fix above (175132 with that text). It must stay at or under the base file size of 175139.

## Verdict
verdict: REQUEST_CHANGES
tip: ea46bb42b5cbabc0102c1481cd9f72955c3f65e2
text-only: no
