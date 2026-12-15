# ENG-232 review 6

- Branch `eng-232-trim-manage-md-under-limit`, tip `d18001ed5c7892554d0760978ce0419104edc663`, base `origin/main` at 7154c9a7. Full review (first review of this ticket).
- Diff: one commit, `commands/manage.md` only, 8 insertions and 13 deletions, all inside `## Rebases` (Rebases callers, retarget step, base-behind outcomes, Babysitting step).

## Blocking findings

None.

## Acceptance criteria

1. (respec 1) Size and headroom: **pass**. `test_manage_md_is_within_its_limit` asserts `budget_failure(path, MANAGE_LIMIT)` is None, and `budget_failure` passes when `size <= limit` (`tests/acceptance/test_load_budget.py:11-20,47-49`). At the base the file is 175156 bytes (`git show origin/main:commands/manage.md | wc -c`), over 175146, so the test fails there. At the tip it is 174518. I checked the open PRs myself with `gh pr list --state open`: #313, #314, #315, #316, #317. #316 is 175253 at its head and 175146 at its merge-base (+107). #314 is 175561 and 175146 (+415). #313, #315 and #317 do not touch the file. The required size is 175146 - 522 - 100 = 174524 or less, and 174518 meets it with 6 bytes to spare. The implementer's report records the base size, the trimmed size, and each PR's growth. I did not run the acceptance test (review runs none). The pass rests on reading the assertion and checking the byte counts.
2. `MANAGE_LIMIT` unchanged: **pass**. `tests/acceptance/test_load_budget.py` is not in the diff, and the limit is still `MANAGE_LIMIT = 175146` (line 8).
3. Only removals or shortenings, no new rule, mode, step or file: **pass**. Every hunk deletes text or swaps a restatement for a shorter pointer to a statement already in the file. The one added phrase is "as the exit 0 bullet below says", which is a pointer.
4. (respec 1) No rule lost: **pass**. I read the full diff against the implementer's table. Each cut, and where its rule still lives:
   - "A failed read logs an `issue:` line, lists the task under Needs you, and makes no call, as for a failed `checkout.sh task`." became "A failed read is handled as a failed `checkout.sh task`." The handling is stated two lines above, at manage.md:1997-1998.
   - ", so a child GitHub already re-pointed prints `unchanged`": this explained one output and states no rule. The `unchanged` line comes from `pr.sh base`, and the `pr.sh` header states it (scripts/pr.sh:39). The manager acts only on `failed:` or a non-zero exit, and that sentence is kept (manage.md:2018). See the notes for a citation slip in the record.
   - The Pushed outcome's "the row stays `in_review`, no gate re-run, no babysitting start": all three are still covered. The exit 0 bullet says it (manage.md:2034-2035), and the Babysitting step makes no call for base-behind (manage.md:2100-2101).
   - The reconcile `direct` clauses (two cuts): the reconcile bullet still says "It is a direct caller of the babysitting step." (manage.md:1988-1989).
   - "so the children passed are an unbroken run ...": this follows from the sentence before it (manage.md:2117-2119).
   - The `--in-flight` Head pin and babysitter `checks-evidence.sh` clause: the "0 with `start`" bullet still states it in full (manage.md:2135-2137).
   - "Every denial is a start the walk needed, ...": this was a rationale. The denial rule stays at manage.md:2142-2144.
5. No dangling section reference: **pass**. No `#`, `##` or `###` heading was added, removed or renamed. A grep of `agents/`, `commands/`, `pipelines/`, `references/`, `docs/` and `README.md` for the removed phrases finds no hits. The `Plugin script calls` pointer in `references/common.md` still resolves.
6. No INVARIANTS.md regressions: **pass**. Details below.

Bug record: the ticket's Context marks the fix as prompt prose only, and the fix has no runnable code. The implementer's table quotes each removed passage from `commands/manage.md` at base 7154c9a next to its replacement, which is the prose-only record. The regression test's failure at the base follows from its assertion (175156 > 175146), as shown under criterion 1.

## Invariants touched

- Rules agree across agents (`commands/**`): **holds**. No rule changed. Each cut restatement leaves its single statement in manage.md, and no other agent, command, pipeline or reference quoted the removed wording.
- Merging stays gated (`commands/manage.md`): **holds**. The `--in-flight` text still says each GREEN merges only through Auto-merge. The bullet it now points to keeps the Head pin and the babysitter `checks-evidence.sh` / `requireChecks` condition.
- Plugin paths stay portable: **holds**. No path was added.
- spec-checklist: Engine invariants items 1, 4 and 5 apply, and all hold. Contracts, Scope and Naming have nothing to apply. The diff is inside the ticket's Scope and touches nothing listed as out of scope.

## Lint

`commands.lint` ran through `run.sh` and passed: bash -n, py_compile, shellcheck (or its skip note), the `test_allow_coverage` file (19 tests, OK), and migration-check. The diff changes no file that lint covers.

## Mutation record

`mutation-items.sh <checkout> origin/main` prints `at d18001ed5c7892554d0760978ce0419104edc663 e3b0c44298fc1c14` with no items, which is the hash of an empty item list. The diff adds or changes no test, so no claim or item rows are owed. The implementer's "Mutation checks: none" matches this.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff changes no UI.

## Non-blocking notes

- The record's second row cites `rebase.sh`'s header as the contract for the `unchanged` output. That line actually comes from `pr.sh base` (scripts/pr.sh:39,184). The conclusion still holds, since the `pr.sh` header states the output, but the citation names the wrong script. This is a report-only inaccuracy, not shipped text.
- manage.md:2127 is now one line of about 200 characters, because the shortened `--in-flight` sentence was joined onto the already-long line holding "A drive pass has no walk ...". The rendered output is the same, and the file already has 155 lines over 105 characters, so nothing blocks. Rewrapping it would be tidier.
- "as the exit 0 bullet below says" (manage.md:2127): two `0` bullets follow under By exit, "0 with `start`" and "0 with `skip`". Only the `start` bullet talks about merging, so the pointer resolves, but "the `0 with start` bullet below" would be exact.
- Process: the implementer reports one bare `git stash` / `git stash pop`, which common.md Checkouts bans. The tree and the commit are unaffected.

## Coverage

- Reviewed: the full `git diff origin/main...HEAD` (`commands/manage.md`). I also read the surrounding `## Rebases` text at the tip (lines 1960-2149), `tests/acceptance/test_load_budget.py`, the headers of `scripts/rebase.sh` and `scripts/pr.sh` for the removed output clause, and every open PR's `commands/manage.md` size at its head and merge-base.
- Applied: INVARIANTS.md, spec-checklist.md, the LESSONS.md entries that match (the one for `commands/**` concerns adding script calls, and none is added), CLAUDE.md and the common.md style sources, and the `REPO.md` Review checklist (Every diff, Engine prompts). Neither checklist section raises anything: the diff adds no step, field or format.
- Not reviewed: no REVIEW.md exists, and the milestone is `none`, so there is no design doc. The LSP was not used because the diff has no code symbols.

## Verdict
verdict: APPROVE
tip: d18001ed5c7892554d0760978ce0419104edc663
