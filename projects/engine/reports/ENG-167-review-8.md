# ENG-167 review 8

- Branch: `eng-167-rebased-pr-restarts-babysitting`, tip `dc19b2ad13a1e13bdd5a0d01c433d56f93d3ba39`, base `origin/main` (0793c9f). Full review, not delta mode.
- Scratch: `worktrees/review-eng-167-rebased-pr-restarts-babysitting`, removed after this report.

## Blocking findings

1. `commands/manage.md:250-252` and `scripts/pass-context.sh:15-17` - contract (text). The sentence the diff edits says each Rebases step "ends in its babysitting step". The new Babysitting step (manage.md:1713-1717) says only the tech-lead update push, babysitter FIXED, and `direct` callers make that call: "The Auto-merge caller makes no call ... nor does base-behind". The sentence lists "a merge" and "a standalone PR behind the base" among those same steps, so the code contradicts it for two of its five routes. This matters because a reader of the "Never check" list, or of the `pass-context.sh` contract, would expect an Auto-merge or base-behind Rebases run to end in a `babysit-start.sh` call. That is the call the step says those callers must never make. Every denial of it is supposed to be a start the walk needed.
   Direction: replace the parenthetical in both files.
   - manage.md: replace `(each routes a push, a babysitter FIXED, a merge whose open PRs are not yet rebased, a standalone PR behind the base, or a rebase an owner answer or the user directs, and ends in its babysitting step)` with `(each routes a push, a babysitter FIXED, a merge whose open PRs are not yet rebased, a standalone PR behind the base, or a rebase an owner answer or the user directs; the push, FIXED, and directed ones end in its babysitting step)`.
   - pass-context.sh header: replace `(each one routes a push, a babysitter FIXED, a merge, a standalone PR behind the base, or a rebase an owner answer or the user directs, and ends in its babysitting step)` with `(each one routes a push, a babysitter FIXED, a merge, a standalone PR behind the base, or a rebase an owner answer or the user directs; the push, FIXED, and directed ones end in its babysitting step)`. Keep the current comment line wrapping (`#   ` prefix, about 100 columns).
   - Facts kept: the five routes in their current order and wording; that a Rebases step can end in its babysitting step; the two files still agree. The only fact dropped is the defect, that every Rebases step ends in it.

## Acceptance criteria

1. `direct` starts at the lowest child, exactly one line - pass. `test_start_is_the_first_listed_entry` has the rows "direct, three children", "two children above the lowest", and "one child". The exact stdout equality rules out a higher child, two starts, or a skip. Mutation M1 (start at `branches[-1]`) is recorded failing at T:78.
2. `update-push` and `fixed` start at the first entry, including a list holding only that entry - pass. There are four rows. M1, M3, and M4 are recorded.
3. Every entry's head is checked - pass. `test_every_entry_is_checked` puts the stale entry first, in a higher position, absent, and two stale at once, all exit 3 with exact stdout. M5 (check the first entry only) is recorded failing. In the code, `stale` is collected over `zip(branches, shas)` (babysit-start.sh:140-152).
4. `babysit` false: `update-push` and `direct` skip, `fixed` starts - pass. The condition at babysit-start.sh:94 matches. Rows and M9 to M11 are recorded.
5. A skip reads neither the graph nor the checkpoint - pass. There are four skip rows (missing row, missing graph and checkpoint, for both rules), and the start path with a missing row exits 1 with empty stdout (`test_start_path_read_failures`). In the code, both skips (lines 94-101) come before `graph.sh` (line 103).
6. `--in-flight` skips `direct` and names the PR - pass (`test_in_flight_skips_direct`, M12 and M13).
7. Usage errors exit 2 before any read, and read failures exit 1 with no stdout - pass. There are 13 usage rows, run with REPO.md removed, so a read-first script exits 1 instead (M42 recorded). Three REPO.md read-failure rows use `fixed`, so a lenient reader would print a start.
8. `test_allow_coverage.py` passes with the new call and fails without the rule - pass, on the implementer's record. M47, dropping the rule, failed at test_allow_coverage.py:235. The rule is at allow.sh:74. I did not run it (acceptance suite).
9. Rebases prose - pass. The Babysitting step (manage.md:1713-1761) covers these points:
   - The call is made by the three callers only, after the last tip record, on both the script path and the agent path.
   - Children are passed up to the first child that was not rebased.
   - Auto-merge and base-behind make no call.
   - A start uses the same call as Mode `babysit` (foreground `checks-evidence.sh` in a drive pass), and its GREEN merges only through Auto-merge, under Head pin.
   - Exits 1, 2, and 3 and a denied call start nothing and reach Needs you or a handoff.
10. Owner-answer scenario - pass. The `direct` caller bullet (1669-1672) applies, and an unknown old tip goes to the rebase agent (1675-1678). Its reported tips are recorded, the call is `direct` with both children, and it starts one foreground walk at the lower child. When the lower child is aborted, no child is passed, and `direct` "Called only when at least one child was recorded".
11. Update-push scenario - pass. Batch gate step 4 makes no start of its own on both paths (1445-1449 and 1457-1462). The Rebases step calls `update-push` with the pushed PRs first. The FIXED bullet (1812-1814) restarts only through the step's `start`.
12. Every statement agrees - fail, on blocking finding 1. The other sites agree:
    - Mode `drive` intro, Mode `babysit` intro, FIXED and ESCALATE bullets, Auto-merge exit 0 bullet;
    - open-PR pass step 2 and `run` step 0.5 in-flight skips;
    - init.md, upgrade.md (both lists and the cost sentence), allow.sh header, guide.md PR row.
    - `agents/`, `pipelines/`, `references/`, and README.md hold no statement of when babysitting starts. I grepped them.
13. No INVARIANTS.md regressions - pass. See the next section.

## Invariants touched

- **Rules agree across agents**: does not hold at the tip, on finding 1 only. Everything else agrees (criterion 12).
- **Merging stays gated**: holds. The script reads state and prints one line, and it makes no `gh` call. A GREEN from the started walk merges only through Auto-merge, under Head pin.
- **Plugin paths stay portable**: holds. The new call is `${CLAUDE_PLUGIN_ROOT}/scripts/babysit-start.sh` (manage.md:1720).
- **State upgrades are never skipped**: not triggered. No REPO.md field, state file format, or state dir layout changed. The script only reads `babysit`, `openPRs.<PR>.headSha`, and graph `branch`/`pr`.

## Bug-ticket record

- Regression at base: the implementer ran the spec at `origin/main` 0793c9f. It failed on `assert_line` with exit 127, because the script is absent. That is the start and head-mismatch assertion naming the bug: nothing decides a start after a Rebases run.
- M46 reproduces the base behaviour inside the script (no start line ever) and fails every start row. I accept this.
- The fix lands at the cause the ticket names: the manager's Rebases step and the Batch gate step 4 order.

## Mutation record

`mutation-items.sh` on `origin/main` printed 28 items: the 3 helper assertions, 8 tests, 8 row items, and 9 assertions. Every item, and every named subtest row under each row item, has a row in the implementer-7 table. Each row has a failing break, and each failure is at the item's own assertion (or through `assert_line`/`assert_silent` called from it). The tests and script are unchanged since the record (tip dc19b2a is the one commit recorded). No pre-existing test was edited.

## Linter

`commands.lint` (bash -n, py_compile, and shellcheck -S warning, with shellcheck present) gave no issues.

## Review bot

REPO.md has no `reviewBot` block, so this section was skipped. There are no bot findings to reconcile.

## Conventions

- The script follows `scripts/rebase.sh`:
  - header shape (usage, read order, stdout, exit codes);
  - `realpath <project>/../..` for REPO.md;
  - the identical `field` sed regex (rebase.sh:118 vs babysit-start.sh:91);
  - `usage`/`fail` helpers;
  - a Python heredoc for parsing (the `scripts/discovery.sh` exemplar).
- The test follows the `tests/acceptance/test_lock.py` exemplar: `ScratchCase`, tables with `subTest`, shared helpers (`assert_line`, `assert_silent`, `record`, `set_babysit`). There is no copied setup.
- allow.sh rule placement and header list match the base group's neighbours (allow.sh:71-73).

## Non-blocking notes

- `agents/rebase.md` says to abort and leave unpushed on a conflict, but never says it stops the children above. The prose claim "the rebase agent ... stop[s] at the first failure" (manage.md:1734-1735) rests on the ticket. The children-passed rule above it already excludes any child above the first one not rebased, so nothing depends on the claim.
- The `direct` caller bullet defines the children as "the open PRs above" the moved branch. For an owner-directed rebase of a milestone stack onto the base (the Q159 evidence case), the moved branch is `baseBranch`. "Open PRs above it" then means the stack the owner named, not every open PR. A follow-up could say so.
- A graph row whose PR cell is empty exits 1 with "graph row ... has PR ''", which is correct. A branch with no row reports "0 graph rows have branch X". Both messages are fine.

## Coverage

- Files reviewed in full:
  - `scripts/babysit-start.sh`
  - `tests/acceptance/test_babysit_start.py`
  - the diff hunks in `commands/manage.md`, `commands/init.md`, `commands/upgrade.md`, `docs/guide.md`, `scripts/allow.sh`, `scripts/pass-context.sh`
- Context read:
  - manage.md: Plugin script calls, Manager lock phases, `run` step 0.5, open-PR pass step 2, Auto-merge conditions, Rebases, Mode `babysit`
  - `agents/rebase.md` cascade
  - `scripts/rebase.sh` REPO.md read, `graph.sh list` format, `tests/acceptance/fixture.py`
- REPO.md Review checklist:
  - Every diff: no REPO.md field changed; plugin paths are fine; the rules-consistency grep found finding 1.
  - Engine prompts: every step is traced to the manager and the script. It reads `TASK-GRAPH.md` and `checkpoint.json`, which the manager writes, and runs headless with the base-group rule.
  - Scripts: the header matches the parsing and exits. No git command acts on a repo, the script makes no destructive step, and nothing depends on login PATH beyond `python3`/`git`, which its siblings use too.
- Not run, per instructions: `test_babysit_start.py` and `test_allow_coverage.py` (acceptance). They are judged by reading and by the implementer's record.
- There was no UI inspection: `commands.preview` is empty and the diff changes no UI. The LSP tool is not available.

## Required fixes

- [ ] commands/manage.md:250 - (text) Replace `(each routes a push, a babysitter FIXED, a merge whose open PRs are not yet rebased, a standalone PR behind the base, or a rebase an owner answer or the user directs, and ends in its babysitting step)` with `(each routes a push, a babysitter FIXED, a merge whose open PRs are not yet rebased, a standalone PR behind the base, or a rebase an owner answer or the user directs; the push, FIXED, and directed ones end in its babysitting step)`.
- [ ] scripts/pass-context.sh:15 - (text) In the header comment, replace `(each one routes a push, a babysitter FIXED, a merge, a standalone PR behind the base, or a rebase an owner answer or the user directs, and ends in its babysitting step)` with `(each one routes a push, a babysitter FIXED, a merge, a standalone PR behind the base, or a rebase an owner answer or the user directs; the push, FIXED, and directed ones end in its babysitting step)`. Keep the `#   ` comment prefix and wrapping.

## Verdict
verdict: REQUEST_CHANGES
tip: dc19b2ad13a1e13bdd5a0d01c433d56f93d3ba39
text-only: yes
