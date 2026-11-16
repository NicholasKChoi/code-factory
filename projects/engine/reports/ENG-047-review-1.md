# ENG-047 review 1

Verdict: **REQUEST CHANGES**

Branch eng-047-checkout-is-ancestor-fail-closed, tip e26ff985e2de11f1d79d087dd017a68a96485192, base origin/main.
Diff: scripts/checkout.sh (+`is_ancestor`, two call sites in `decide_reconcile`), tests/acceptance/test_checkout.py (one test replaced), CHANGELOG.md.

The production change is correct: `is_ancestor` (scripts/checkout.sh:371-376) returns 0/1 and dies 1 on any other status; `decide_reconcile` is called in the top-level shell (reconcile, line 467), so `die` exits the script before `action` is set and before any move in `reconcile`. The defect is in the tests: the diff silently removes the only coverage of `guard_replay`'s merge-base failure branch.

## Blocking findings

1. tests/acceptance/test_checkout.py:912-920 (`test_failing_guard_reads_exit_1_leaving_the_branch`, row `" merge-base --is-ancestor "`) - test - the row can no longer fail on a `guard_replay` regression. Its wrapper exits 128 on every `merge-base --is-ancestor` call. Before this diff, probes 1 and 2 in `decide_reconcile` read 128 as "no" and the third call, in `guard_replay` (scripts/checkout.sh:414), produced the asserted "git merge-base failed". After this diff, probe 1 (`is_ancestor "$ck" "$remote_sha" "$local_sha"`, line 388) dies with the same message and exit 1 first, so `guard_replay` is never reached. Mutation that now passes the test: delete `(( rc == 0 )) || die 1 "git merge-base failed in $ck"` at scripts/checkout.sh:417; `guard_replay` would then treat a 128 as "is an ancestor", run rev-list, and replay, but the row still sees exit 1 from `decide_reconcile`. Why it matters: the fail-closed guard on the replay path (a destructive move) loses its only test while the test still reports green. Direction: keep the row's assertions (exit 1, "git merge-base failed", snapshot and branch unchanged) and change only its setup so the first two `--is-ancestor` calls reach real git and only the third call (the guard's) exits 128. Precondition, already in the test's setup: the branch is diverged (`advance_origin` plus a local commit), so real git answers both `decide_reconcile` probes with exit 1 and the cherry step finds one local-only commit, reaching `guard_replay` with prev = `self.created`. Before the mutation above: exit 1 "git merge-base failed". After it: exit 0 with `updated <path> <sha>`. Optionally also assert the counter reached 3, so the test fails loudly if the guard stops being the third call.

2. tests/acceptance/test_checkout.py:538-545 - convention - the new test writes its own nth-call counter wrapper, a near-copy of `noisy_git` (tests/acceptance/test_checkout.py:179-187) that differs only in the exit status (128) and in answering earlier matches with exit 1. Finding 1 needs the same wrapper a third time. Direction: give `noisy_git` the exit status as a parameter and an optional status for matches before the nth (default: pass through to real git), e.g. `noisy_git(pattern, nth=None, code=1, earlier=None)`. Then the new test calls `self.noisy_git(" merge-base --is-ancestor ", nth, code=128, earlier=1)` and the guard row calls `self.noisy_git(" merge-base --is-ancestor ", 3, code=128)`. Existing callers keep `code=1`.

## Spec gaps

None.

## Acceptance criteria

- First ancestor check fails (status not 0/1) -> exit 1 naming the failed merge-base, branch/HEAD/index/tree unchanged; a test fails on fall-through: **pass**. scripts/checkout.sh:388 via `is_ancestor`; test subtest `failing_probe=1` asserts exit 1, "git merge-base failed", `snap` (heads, HEAD symref, index, config, files) and HEAD unchanged. On fall-through the branch is diverged with no local-only commits, so the old code resets and exits 0 (the replaced test asserted exactly that `updated` line), failing `assert_exit(done, 1, ...)`. Implementer's mutation record confirms.
- Second ancestor check fails, first answers a real exit 1: **pass**. Subtest `failing_probe=2`: call 1 exits 1 (matches the genuine answer on this rebased origin), call 2 exits 128. A script that ignored the second status would reset and exit 0.
- Genuine "not an ancestor" still reaches the cherry check and replays/resets as before; pre-existing tests keep their assertions: **pass** for the production behavior (status 1 returns 1 unchanged; reset and replay tests unedited). Coverage note: see finding 1, the guard row keeps its assertions but no longer exercises its path.
- No test simulates a git failure with exit 1 for a `--is-ancestor` probe: **pass**. Only `--is-ancestor` fakes are the new test (128; its exit 1 is a "no" answer, not a failure) and line 916 (128). No `fail_git`/`noisy_git` call targets merge-base.
- git's stderr stays prefixed with `checkout.sh:`: **pass**. `is_ancestor` goes through `git_p`; the new test calls `assert_raw_prefixed`, and `co` checks every stderr line starts with `checkout.sh: `.
- No INVARIANTS.md regressions: **pass** (see below).

Bug-type check: the implementer's report records a mutation check (`rc <= 1` -> `rc <= 128`) failing both subtests on `assert_exit(done, 1, "git merge-base failed")` with exit 0, the assertion that names the bug. The fix lands at the cause the ticket names (`decide_reconcile`'s two probes). The one pre-existing test edited (`test_failing_merge_base_probe_still_leads_to_the_cherry_check`) is the one the ticket's Scope says to replace.

## Invariants touched

- Merging stays gated (Paths scripts/**): holds; no gh call added.
- Other invariants: paths not touched.
- LESSONS.md fail-closed rule (scripts/**): upheld by the production change; finding 1 is about its test coverage on the guard path.
- criticalPaths: scripts/checkout.sh symbols read_rows, judge_checkout, clear_scratch_path not changed.

## Spec checklist

Contracts/Scope/Naming: `is_ancestor` names intent; no Out of scope item implemented (guard_replay, cherry, replay/undo untouched); no invented constant. Engine-invariant items: the gh item applies (scripts/**) and holds; the rest do not match the paths.

## Lint

`commands.lint` (bash -n, py_compile, shellcheck -S warning) via run.sh: exit 0, no output (shellcheck present, clean).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Review checklist (REPO.md)

- Every diff: no REPO.md field or state format change; no plugin paths; no rule in agents/commands/pipelines/references changed; CHANGELOG Unreleased entry present and accurate.
- Scripts: usage header exit 1 ("git or filesystem failure") covers the new exit; no header change needed. Every git call in `is_ancestor` runs `-C "$ck"`, the checkout passed from `reconcile`. The destructive steps in `reconcile` (ff, reset, replay) are now decided by commands whose failure stops with non-zero exit: sha_of, both probes, cherry, guard_replay. No `-A` staging.

## Doc claims

- `is_ancestor` comment, scripts/checkout.sh:370: "Returns 0 when <a> is an ancestor of <b> and 1 when it is not; any other git status exits 1." True of lines 371-376.
- CHANGELOG bullet: true; both checks are in `decide_reconcile`, reached only by `checkout.sh task`.

## Non-blocking notes

- tests/acceptance/test_checkout.py:551 restores `refs/remotes/origin/eng-1` with a raw `update-ref`; the replay test class has `unfetch_origin` (line ~806) for the same step, but it is on a different class, so this is acceptable as is.
- The ticket allowed sharing a helper with `guard_replay`; the implementer kept them separate because `guard_replay` maps status 1 to exit 4. Fine.

## Coverage

Reviewed: scripts/checkout.sh (header, die/git_p/on_err trap with `set -Eeuo pipefail`, is_ancestor, decide_reconcile, guard_replay, reconcile and its callers), tests/acceptance/test_checkout.py (helpers 40-215, GitStderrTest, replay guard tests 880-925), CHANGELOG.md. Grepped repo for other `--is-ancestor` uses (only agent prompts in agents/tech-lead.md and agents/rebase.md, unrelated). No acceptance tests run (role rule); judgments on test behavior are by reading. UI inspection: not applicable (no browser UI; `commands.preview` empty). No LSP used.
