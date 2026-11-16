# ENG-047 review 2

Verdict: **APPROVE**

Branch eng-047-checkout-is-ancestor-fail-closed, tip 95002f56f6d02192ea74e7e949f9bad90c6dc40b, base origin/main. Full review after rework 1 (I bounced e26ff985). Commits: e26ff98 (fix), 95002f5 (test-only rework). Diff: scripts/checkout.sh (`is_ancestor`, two call sites in `decide_reconcile`), tests/acceptance/test_checkout.py (`noisy_git` extended, one test replaced, guard row re-set-up), CHANGELOG.md.

## Blocking findings

None.

## Rework 1 required fixes

- Extend `noisy_git(pattern, nth=None, code=1, earlier=None)` and use it in both places; delete the near-copy: **landed**. tests/acceptance/test_checkout.py:179-189 takes `code` and `earlier`; the wrapper prints RAW_GIT and exits `code` on the nth match, exits `earlier` on matches before it when set, else falls through to real git. The private wrapper in the probe test is gone; line 540 calls `self.noisy_git(" merge-base --is-ancestor ", nth=nth, code=128, earlier=1)`. Existing callers (473, 486, 529, 549, 556, 563) keep the default `code=1`.
- Guard row: assertions kept, only the third `--is-ancestor` exits 128: **landed**. Lines 907-911: row `(" merge-base --is-ancestor ", 3, ...)` with `noisy_git(pattern, nth=nth, code=128)`; calls 1 and 2 reach real git. Asserts unchanged (exit 1 with the message, `snap` and HEAD unchanged, `unfetch_origin`). The rev-list row now goes through `noisy_git(..., None, code=128)`: same exit 128 as before, plus a RAW_GIT stderr line, which `assert_exit` (assertIn) tolerates.
  Traced: scripts/checkout.sh has three `--is-ancestor` calls (373 via `is_ancestor` twice per `decide_reconcile`, 414 in `guard_replay`), and `task` runs `decide_reconcile` once (467). On the diverged setup (`advance_origin` + local commit) real git answers 1 to both probes, cherry yields one `+` line, so `guard_replay` runs with prev = `self.created` and its probe is call 3. Deleting `(( rc == 0 )) || die 1 "git merge-base failed in $ck"` (line 416; my review 1 said 417, off by one) lets the 128 pass as an ancestor, rev-list and replay run, exit 0: the row fails on `assert_exit`. The implementer's report records exactly this mutation failing (`0 != 1`).

## Spec gaps

None.

## Acceptance criteria

- First ancestor check fails (not 0/1) -> exit 1 naming the failed merge-base, branch/HEAD/index/tree unchanged; a test fails on fall-through: **pass**. `is_ancestor` (scripts/checkout.sh:371-376) dies 1 "git merge-base failed in $ck" before `action` changes; subtest `failing_probe=1` asserts exit 1, the message, `snap` and HEAD unchanged. Fall-through on the rebased origin with no local-only commits would reset and exit 0.
- Second check fails with the first answering exit 1: **pass**. Subtest `failing_probe=2`: call 1 exits 1 (the genuine answer on this setup), call 2 exits 128.
- Genuine "not an ancestor" still reaches the cherry check and replays/resets as before; pre-existing tests keep assertions: **pass**. Status 1 is returned unchanged; reset/replay tests unedited; the guard test's assertions unchanged and its merge-base row now again reaches `guard_replay` (see above).
- No test simulates a git failure with exit 1 for a `--is-ancestor` probe: **pass**. The only `--is-ancestor` fakes use 128 for the failure; the `earlier=1` exit is a "no" answer matching real git, not a failure.
- git's stderr stays prefixed with `checkout.sh:`: **pass**. `is_ancestor` uses `git_p`; the probe test calls `assert_raw_prefixed`.
- No INVARIANTS.md regressions: **pass**.

Bug-type check: implementer-1 recorded the regression test failing at the base behavior on `assert_exit(done, 1, "git merge-base failed")`; implementer-2 recorded the `is_ancestor` status-check mutation failing both subtests. The fix lands at the cause the ticket names. The only pre-existing tests edited are the one the ticket's Scope replaces and the guard row whose setup review 1 dictated (assertions unchanged).

## Invariants touched

- Merging stays gated (Paths agents/**, commands/manage.md, pipelines/**, scripts/**): holds; no gh call added.
- State-format invariant (templates/**, migrations/**, scripts/*state*.sh, scripts/init-state.sh): paths not touched.
- LESSONS.md fail-closed rule (scripts/**, migrations/**): upheld; both new probes and the guard probe now stop on a git failure, and each has a test that fails without the check.
- criticalPaths: scripts/checkout.sh symbols read_rows, judge_checkout, clear_scratch_path not changed.

## Spec checklist

Contracts/Scope/Naming: `is_ancestor` names intent; Out of scope (guard_replay logic, cherry, replay/undo) untouched in production code; no invented constant. The gh-gating item applies (scripts/**) and holds; the state-format item does not match.

## Lint

`commands.lint` (bash -n, py_compile, shellcheck -S warning) via run.sh in the scratch: exit 0, no output.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Review checklist (REPO.md)

- Every diff: no REPO.md field or state format change; no plugin path references; no agent/command rule changed; CHANGELOG Unreleased entry present and accurate.
- Scripts: usage header's exit 1 (git or filesystem failure) covers the new exit; every git call in `is_ancestor` runs `-C "$ck"`; each command deciding the destructive steps in `reconcile` (sha_of, both probes, cherry, guard_replay probe and rev-list) stops with non-zero exit on failure. No `-A` staging.

## Doc claims

- scripts/checkout.sh:370 `is_ancestor` comment: true of 371-376.
- `noisy_git` docstring (test_checkout.py:180-181): true of the wrapper; `earlier` only applies with `nth`, as stated.
- CHANGELOG bullet: true.

## Non-blocking notes

- The `earlier` parameter has one caller (line 540) and there gives the same answer real git would (call 1 on the rebased origin is genuinely "no"); review 1 asked for it, and it keeps subtest 2 independent of the fixture's history. Fine as is.
- Review 1's optional counter assertion (guard probe is the 3rd call) was not added; the mutation record shows the row fails without the guard check, so not required.

## Coverage

Reviewed: full branch diff; scripts/checkout.sh 360-440 (is_ancestor, decide_reconcile, guard_replay) and call sites 467/554/578/582; tests/acceptance/test_checkout.py helpers 75-215, GitStderrTest 460-560, RepeatTest guard tests 880-925; CHANGELOG.md; INVARIANTS.md/LESSONS.md/spec-checklist.md Paths entries. No acceptance tests or mutation runs by me (role rule); test behavior judged by reading plus the implementer's mutation records. UI inspection: not applicable (`commands.preview` empty, no browser UI). LSP not used.
