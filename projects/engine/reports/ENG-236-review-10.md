# ENG-236 review 10

- Ticket: ENG-236 (Bug, high risk). Branch `eng-236-refresh-failed-checks`, tip `74a0cff815f91787ae3ae66aa8e35b5612e4e422`.
- Base: `origin/main` at `ace800bb1d585806a5c6e8bb28a1678372d92e09` (merge base equals it). Full review, not delta mode (first review).
- Scratch: `worktrees/review-eng-236-refresh-failed-checks`.

## Blocking findings

None.

## Acceptance criteria

1. pass: `test_next.py:562` row "checks-failed at a new head" in `test_retryable_and_new_head_declines_pick_merge` (milestone none and M1). The implementer's Bug regression record shows it failing at base `ace800b` on `assert_merge` (`test_next.py:569 -> 539`, `('continue','no') != ('merge','no')`), which is the assertion that names the bug. `fires` now uses `HEADED` (`scripts/declines.py:40,97`).
2. pass: four non-firing rows at `test_next.py:591-596` (same head, carried head abbreviated, no carried head, no recorded head). "Always fires" fails the same-head row. An inverted comparison fails the same-head row, and fails the new-head row in criterion 1. The record has a break for each row.
3. pass: `test_merge.py:265-286`. checks-failed is in the head-comparing rows (new head, no carried head, same head, abbreviated both ways, no head given). stack, no-head, checks-pending, and merge-failed are still head-blind. Code: `declines.prints` (`declines.py:84-89`).
4. pass: `test_next.py:761-777` loops over risk and checks-failed. It checks that the decline at the new head prints once, that the PR no longer fires (`pick: continue`), and that a repeat at the same head prints nothing.
5. pass: `test_merge.py:383-398` checks one PUT carrying `expected_head_sha=PIN`, the pushed line, exit 0, and the whole checkpoint (other keys and entry fields kept). It then runs `next.sh` and asserts `pick: merge` with `why` naming `#12 checks-failed`.
6. pass: `test_merge.py:400-431` covers all nine selection rows with no gh call, an unchanged snapshot, and empty stdout with exit 0. The awaiting_merge positive control is included. `test_merge.py:433-445` covers closed, another base, and `behind_by` 0 (no PUT, no write).
7. pass: `test_merge.py:447-472` has eight dedupe rows: the same tip full and abbreviated in both directions, another tip, a later pushed or recorded line, another PR's line (`#123`), and a failure after a pushed line.
8. pass: `test_merge.py:474-492` covers a rejected PUT, a head that never moves (including an abbreviated read of the old head), and view or compare failures. Each prints failed with exit 1, leaves the snapshot unchanged, and the PUT count is checked.
9. pass: `test_merge.py:494-506` records the head without a PUT, and skips when the recorded head is the same commit (full or abbreviated).
10. pass: `test_merge.py:508-525`, one row each for no file, no openPRs, and no entry. The whole file is compared.
11. pass: `test_merge.py:527-534` uses a read-only project dir. It checks the failed line names the pushed head and "did not record it", exit 1, exactly one PUT, and an unchanged snapshot.
12. pass: `test_merge.py:536-545` covers four unreadable shapes. Each prints failed before any gh call and leaves the file unchanged.
13. pass: `test_merge.py:547-570` has 12 usage rows. Each exits 2 with `usage:` on stderr, makes no gh call, and writes no file.
14. pass: the `refresh` helper (`test_merge.py:370-371`) asserts no `pr merge|ready|create|close` on every call. `refresh.py` makes no git call, so it cannot push.
15. pass: I read the edited sites against the code:
   - manage.md: step 0.5 refresh call (1253-1259), `next` step 2 class list (1148-1149), Recorded PR head (1796-1797), Repeat rule (1949-1953), and Accepted cost (1329-1332).
   - guide.md: lines 151 and 496-499.
   - Permission text: allow.sh:14-15, init.md:186, and upgrade.md:54.
   - No remaining statement in agents/, commands/, pipelines/, references/, docs/, or README says checks-failed never fires or is head-blind.
16. pass: `wc -c commands/manage.md` = 175956 and `MANAGE_LIMIT` = 180000. The test file has no diff. `test_load_budget` passes (run as part of lint).
17. pass: no INVARIANTS.md regressions (below).

## Invariants touched

- Merging stays gated: holds. `refresh.py` makes only three gh calls: `pr view`, `api compare`, and `api -X PUT .../update-branch` (`refresh.py:101,131,145,153`). Update-branch neither opens, un-drafts, nor merges a PR, and the ticket scopes it.
- Rules agree across agents: holds. Every statement of the checks-failed repeat and fire rule agrees with `declines.prints` and `declines.fires`. The babysitter and the other agents name no checks-failed retry. Mode `merge` step 1 runs 0.5 whole, so it inherits the call; the ticket says not to edit it.
- Plugin paths stay portable: holds. manage.md calls `${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh`.
- State upgrades are never skipped: not touched. `openPRs.<PR>.headSha` already exists, and no format or REPO.md field changes.

## Contract

- spec-checklist:
  - Key surfaces: `checkpoint.json` `openPRs.<PR>.headSha` is used as CONTEXT.md names it.
  - Scope: nothing out of scope is implemented. The milestone check is at `refresh.py:51`, and there is no rerun path and no babysitter change.
  - No invented constants for open questions: the 12 reads and 5 s interval come from the ticket.
  - The naming change `FINAL` to `HEADED` states the set's meaning. No other file imports `FINAL` (grep over scripts, bot, and tests).
- Pre-existing test edits each fall under the ticket's Tests bullets:
  - The repeat-rule rename and its rows: bullet 3.
  - The MergePickTest row moves and additions: bullet 1.
  - Shared parsing: bullet 2.
  - The convergence test widened to checks-failed: this is the existing test of the criterion 4 flow, and its risk assertions are unchanged.
  - No ENG-234 row carries a checks-failed head with a different recorded head.
- Mutation record:
  - `mutation-items.sh` over `origin/main..HEAD` prints `at 74a0cff... a881ef5165cb910d`, the same hash as the implementer report. No acceptance-test report of this ticket exists, so the comparison applies.
  - Every item the script prints has a row with a failing `file:line` that is the item's own assertion, or a helper assertion it calls.
  - Each test name's claims have claim rows, and each claim row's failing assertion checks that claim.
  - For stated choices, the rejected alternatives are working implementations: substring pr, exact text instead of same commit, the latest failed line instead of the latest line, and first line wins.
- Bug record: present and valid (criterion 1). The fix lands at the cause the Context names (`declines.fires` and `prints`, and the missing new-head path).
- Doc claims: I checked each one in the implementer's list against the code it cites. The `merge.sh` refresh header matches `refresh.py` step for step: order, skip and failed classes, output lines, and exits.

## Lint

`commands.lint` exit 0 in the scratch. It covers bash -n, py_compile, shellcheck, test_allow_coverage, test_load_budget, and migration-check.

## Bot reconciliation

REPO.md has no `reviewBot` block, so none ran.

## Correctness probe

I ran `merge.sh refresh` end to end against a fake gh in a temp project, with default reads and a 0 interval:
- A time-prefixed `refresh: #12 failed at <8-char tip>` line blocked a call at the full tip. It printed nothing on stdout, gave one stderr reason, exited 0, and made no compare or PUT.
- A call at another tip made one compare (`<tip>...<head>`) and one PUT with `expected_head_sha`, polled once, and printed `pushed`. It created `checkpoint.json` (0644) with `openPRs.12.headSha` and left no temp file.

## Conventions

- `refresh.py` follows `declines.py` and `next.py`: a stdlib module beside `merge.sh`, with a docstring contract that points at the caller's header.
- Its checkpoint read, validation, and write mirror `retro-gather.sh:690-708` (FileNotFoundError as `{}`, a shape check, then a temp file and `os.replace`).
- The graph read through `graph.sh list` mirrors `rebase.sh:217-218`, including turning a failed read into a `failed` result.
- Tests reuse `MergeMessageCase`, the logged-arguments gh stub shape (`MergeRunTest.stub`, `test_merge.py:25-41`), and subTest tables.
- No validator over the threshold: the checkpoint is checked by hand, which the PROJECT.md Decision of 2026-11-23 allows.

## Non-blocking notes

- `commands/manage.md:1255`: the refresh call states no Bash tool timeout, while Rebases states 600000 ms for `rebase.sh`.
  - By default a push path takes about 60 s of waits plus up to 14 gh calls, and each gh call may run up to 120 s (`refresh.py:17`). The default 2-minute Bash timeout can therefore kill the script after a PUT and before it prints or records anything.
  - The next pass at the same tip recovers through the `recorded` path, so nothing is lost, but the pass logs nothing for that PR.
  - Consider adding "with a Bash tool timeout of 600000 ms" in a later ticket.
- `refresh.py:475,485`: `merge.sh refresh` rewrites `checkpoint.json` while the manager may hold an earlier read from step 0.4.
  - The manager's Edit tool refuses a stale file, so a lost write is unlikely, but nothing in manage.md tells the manager to re-read after step 0.5.
- `refresh.py:345`: a failed `graph.sh list` is reported as `failed`, and that line then dedupes the PR at that base tip. The implementer flagged this design choice. It matches `rebase.sh`, and the ticket says only that a missing or unselected row is a skip.
- `docs/guide.md:497-499` says a checks-failed standalone PR whose base moved is "first brought up to date". This is a summary: the refresh runs only in passes where 0.2's batched read ran, and only for a decline that carries a head. It is acceptable for the guide's level of detail.

## Coverage

- Files reviewed in full diff:
  - commands/init.md, commands/manage.md, commands/upgrade.md, docs/guide.md
  - scripts/allow.sh, scripts/declines.py, scripts/merge.sh, scripts/refresh.py (new)
  - tests/acceptance/test_merge.py (classes MergeDeclineHeadTest and MergeRefreshTest read whole), tests/acceptance/test_next.py
- Context read: manage.md step 0 (reconcile), Auto-merge Decline line and Repeat rule, the Needs you listing, `graph.sh` list, and `rebase.sh`'s graph read.
- Per instructions I ran no acceptance tests. Their coverage is judged by reading and by the implementer's run and mutation record.
- UI inspection did not run: `commands.preview` is empty and the diff has no browser UI.
- REPO.md Review checklist:
  - Every diff: no REPO.md field changed, plugin paths are portable, rules are consistent.
  - Engine prompts: the step runs in the manager. Its inputs are `$PROJECT_DIR`, the 0.2 base tip, and `<host>/<repo>` from REPO.md.
  - Scripts: the usage header matches the parsing and the exits. Each gh call is explicit about `--repo` and `--hostname`. There is no destructive step: the only write is an atomic replace of checkpoint.json. Nothing relies on the login PATH beyond `python3` and `gh`, which `decline` already uses.
- No REVIEW.md exists at the repo root.

## Verdict
verdict: APPROVE
tip: 74a0cff815f91787ae3ae66aa8e35b5612e4e422
