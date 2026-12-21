# ENG-250 review (10)

- Branch `eng-250-batch-py-batch-gate-step-1`, tip `3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43`, base `origin/main` (merge-base 3ddccee). Full review (first review of this ticket).
- Diff: `scripts/batch.py` (new), `tests/acceptance/test_batch.py` (new), `commands/manage.md`, `agents/tech-lead.md`, `commands/upgrade.md`, `docs/guide.md`.
- origin/main has since moved one commit (87bebda, drive usage cap; touches `commands/manage.md` and `tests/acceptance/fixture.py`). `git merge-tree` of the tip with origin/main is clean.

## Blocking findings

none

## Acceptance criteria

1. Fill: pass. `order` (batch.py:329-353) fills only when the `headSha` key is absent, only on gh `OPEN` with a 40-hex head, over `gate.everything` (candidates plus every row they reach), with one `state.update_checkpoint` call that keeps other keys. Not-OPEN and gh failure warn and keep exit 0. `test_fills_only_absent_open_heads_of_candidates_and_their_dependencies` covers a present head kept (#12, with `rerunTally` and `retro` kept), a MERGED head not written (#14), a non-candidate dependency filled (#13), and a failing gh (#15). The gh call list shows #12 was not asked.
2. Sync lines: pass. `Gate.chain` (batch.py:176-182) follows candidates only and is transitive. `_bottom_up` breaks ties naturally. The test pins `ENG-1 ... ENG-3 ENG-2`, ENG-9 (a non-candidate) not listed, ENG-10 after ENG-4, and `none`.
3. new/update/skip and base: pass. See `Walk.decide` (batch.py:434-469) and the `test_decision_table` rows "update other head", "update no head", "skip on ...", and "update base is the member below".
4. (respec 1) Skip propagation and the sample stack: pass. `Walk.status` maps an in-memory `skip` to `in_review`. `test_design_sample_stack` pins the `design/M6.md` sample verbatim (M6.md:277-282) in both variants. The rows "new above skipped is dep-open" and "skip on an unbatched candidate" cover the rest.
5. (respec 1) Base-only conditions: pass. `base_only` and `reason` (batch.py:412-422) check the reasons in the order the ticket gives. The rows "update dep-open above member" (no `base-only W` line), "update dep-moved", "update dep-moved no head", and "update dep-status" cover it. No base-only id appears in any pinned `batch:` line.
6. Stopped and missing checkout: pass. Rules 1-3 at batch.py:437-444. `test_stopped_task_and_its_dependents_leave` has ENG-2 same-head and not skipped. `test_missing_checkout_is_stopped` checks the stderr line.
7. (respec 2) Hand-off check: pass. `check_handoff` and `read_record` (batch.py:356-384) run before any output. `test_hand_off_check` covers each case in its own subTest: omitted id, both flags, unknown id, synced above stopped, a record with an id dropped, and a missing record. It also covers the accepted skipped-line case, which prints `dep-stopped`.
8. (respec 2) Own-commit check: pass. `pre_call` (batch.py:272-287) records the tip and own-commit list. `own_commits_pass` (batch.py:387-393) applies the absent, no-origin, same-tip, and same-head skips, and fails on an `error` record or a failed command. `test_own_commit_check` covers rewritten, dropped, added, replayed (joins as update), rewritten onto the recorded head (skip), no origin at order, and no checkout at order.
9. (respec 2) All skipped or left, and determinism: pass. `test_repeat_call_is_stable_and_writes_nothing` compares bytes and mtime of checkpoint.json, TASK-GRAPH.md, and the record across two calls.
10. (respec 3) Unwritable record: pass. `write_record` raises before any gh call. `test_unwritable_record_stops_before_gh` checks exit 2, empty stdout, the path on stderr, zero gh calls, and a following `members` exit 2.
11. (respec 3) Table-driven membership test: pass. `test_decision_table` has 18 rows covering new (dep-open, dep-status), update (dep-moved twice, dep-open, dep-status), skip (dep-moved, dep-status), one shared base-only line, and a base taken from the base-only branch. Every row asserts the exact lines.
12. Cycle and malformed state: pass. `_closure` names the cycle path, and `Fail` gives exit 2 with empty stdout. `test_unreadable_state_and_cycles_are_exit_2` runs both sub-commands under each spoil.
13. (respec 2) manage.md step 1 (prose): pass.
    - The order is `order`, sync, `members`, and each call is in the Call shape (manage.md:19-24) under the `Bash(python3 $scripts/batch.py *)` rule (allow.sh:88).
    - The table covers every line form and `leave` reason, including `own-commits` as a human-stop.
    - Exit 2 or a denied call is a gate stop with an `issue:` line.
    - The skipped-line rule is stated, and every other id goes in `--synced` or `--stopped`.
    - Step 1 states that `order` takes the record and `members` runs the check, and takes no hand check.
    - The Risk paragraph keeps the `batch-risk.sh` call and its fallback.
    - The removed membership prose is not restated.
    - Size: 165,915 B against 169,049 B at the merge-base. `test_allow_coverage.py` and `test_load_budget.py` pass in lint.
14. (respec 2) Doc sites (prose): pass.
    - BATCH row (guide.md:168) and upgrade list (upgrade.md:60) name `batch.py`.
    - Mode `run` step 5 (manage.md:1216) points at `members`.
    - Step 2's stop parenthesis names `own-commits` (manage.md:1595).
    - Step 4's pointer names `references/common.md` Checkouts (manage.md:1631), which defines the pre-call record.
    - The other step 2-4 sentences the ticket lists still hold: `simplify: none (step 1 Risk)`, `(step 1 decides update)`, `skip` member (batch-risk's `member: skip`), "not in the brief", "contains any base-only branch", "the step 1 `tech-lead:` model", "never a base-only branch", "a task skipped in step 1", and "not pushed and is not synced here".
    - tech-lead.md:3, :120, and :135 still hold.
15. (respec 2) Invariants, gh arguments, and refs: pass. `test_gh_is_only_asked_for_heads_and_no_ref_moves` pins the exact gh argv list and compares `for-each-ref` of every checkout before and after `order` plus `members`. batch.py runs git only as `rev-parse`, `log`, and `patch-id`.

## Invariants touched

- **Rules agree across agents**: holds. Every statement of membership, sync, and own-commit handling in `commands/`, `agents/`, `pipelines/`, `references/`, and `docs/` was searched and agrees with the script header. `references/common.md` Checkouts is unchanged, and step 4 and Rebases still take their own record.
- **Merging stays gated**: holds. batch.py's only gh call is `pr view` (batch.py:310). It has no push, create, ready, or merge.
- **Plugin paths stay portable**: holds. Both new calls use `${CLAUDE_PLUGIN_ROOT}`.
- **State upgrades are never skipped**: not touched. The sync record is a transient file under the gitignored worktreeRoot. `walk_checkouts` skips non-directories (checkout.sh:239), so neither `clean` nor `scratch` sees it.

## Tests and the mutation record

- `mutation-items.sh check <task checkout> origin/main reports/ENG-250-implementer-9.md` printed nothing and exited 0. No `--skip-hash` was needed, since no acceptance-test report exists.
- I read the claim rows against each test name. Each named claim has a row whose failing line is an assertion of that claim. Examples:
  - The "only absent / open / of candidates / and their dependencies" rows fail on :130. Each break changes the printed `filled` lines there.
  - The "no ref moves" row fails on :183 (the `for-each-ref` compare).
  - The "before gh" row fails on :166.
  - Each subTest break in `test_hand_off_check` and `test_own_commit_check` fails only its own subTest.
- No pre-existing test was edited.
- Tests are tables or subTest loops where cases differ only in data. Shared setup lives in `BatchCase` helpers.
- I ran no acceptance tests (role rule). The implementer ran `test_batch.py` alone: 13 OK.

## Lint

`commands.lint` exited 0: bash -n, py_compile, shellcheck, test_allow_coverage, test_load_budget, and migration-check.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run. `commands.preview` is empty and the diff changes no browser UI.

## Non-blocking notes

- batch.py:442-444: a PR-less candidate with no task checkout prints `leave <id> stopped` plus a stderr line. The manager's table routes `leave <id>` (other reasons) to "stays `tested`" only, with no Needs you entry, so the stall repeats silently each pass. This follows the ticket and design ("leave stopped and a stderr line"). It is rare in production, since a `tested` task keeps its checkout. A later ticket could route `stopped` without a sync to Needs you.
- manage.md:1216: Mode `run` step 5 now launches the gate whenever a group has any `tested` task. Before, it launched only when a viable batch or skip existed. A task waiting `dep-open` now costs one `order` and `members` call per pass. The result is still correct: `batch: none` ends the gate.
- batch.py:272-287: when `<worktreeRoot>/<branch>` exists but is not a git checkout, `git -C` walks up to the state clone. The record would then say `no-origin`, but `members` still leaves the task `stopped` because the tip lookup fails. This is not production-reachable in practice, since checkout.sh refuses such a dir.
- `read_record` cannot tell a record left by an earlier `order` on the same sync ids and branches from a fresh one. The ticket bounds the check to "a set of ids other than the sync ids". The stale-tip case is bounded by step 4's re-check.
- The base moved by 87bebda, which touches `commands/manage.md` (+804 B) and `tests/acceptance/fixture.py`. The merge is clean, and the post-merge manage.md stays below the merge-base size.

## Coverage

- Read in full: `scripts/batch.py`, `tests/acceptance/test_batch.py`, the whole diff of `commands/manage.md`, `agents/tech-lead.md`, `commands/upgrade.md`, and `docs/guide.md`.
- Read for context:
  - manage.md Batch gate steps 2-4 and Plugin script calls;
  - tech-lead.md:115-136;
  - `scripts/state.py` (`deps`, `recorded_head`, `update_checkpoint`);
  - checkout.sh `walk_checkouts`;
  - `tests/acceptance/fixture.py` `ScratchCase`;
  - `design/M6.md` `scripts/batch.py`, sample, and Behavior rules;
  - INVARIANTS.md, spec-checklist.md, LESSONS.md, CONTEXT.md, and PROJECT.md.
- I checked every TASK-GRAPH.md `pr` cell in this state against the script's `pr` pattern; all pass.
- REPO.md Review checklist: I applied "Every diff", "Engine prompts", and "Scripts". No destructive step is in the diff, and the write is atomic.
- No REVIEW.md exists, and no LSP tool was available.

## Verdict

verdict: APPROVE
tip: 3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43
