# ENG-299 review 8

Branch `eng-299-port-batch-risk`, tip `1dd6bcddb48fb2b504f5467d430703f92dab3c8e`, base `origin/main` (merge base
`c4a1099df1b306d8d2d0c2dd2762187f0e46f759`). This is rework 1 of a tip this gate bounced
(review 6, bounced tip `7b8d310a5b221544ef4fc6dd13254709f4faa8b2`). I reviewed the delta `7b8d310..1dd6bcd`
against the review 6 Required fix. I also re-ran the full-range mutation-record check and lint. Scratch:
`review-eng-299-port-batch-risk`.

## Blocking findings

None.

## Delta check

- The delta is one commit (`1dd6bcd test: Assert batch-risk.py has no exec bit`). It adds one line at
  `tests/acceptance/test_batch_risk.py:83` and nothing else: no other file and no other line changed.
- The line is the Required fix verbatim: `self.assertFalse(os.stat(path).st_mode & 0o111, "scripts/batch-risk.py has an exec bit")`.
  It sits before the run (now :84-85), as required. `os` is already imported, and `path` is the
  plugin-root path of `scripts/batch-risk.py` (:76).
- The assertion can fail. The index mode of `scripts/batch-risk.py` is `100644` (`git ls-files -s`), so it holds
  today, and it fails under `chmod 0755`. The implementer recorded that break failing at :83 with
  `AssertionError: 73 is not false`.
- The record has a claim row `claim tests/acceptance/test_batch_risk.py:83 without the exec bit` whose failing
  line is :83, the exec-bit assertion itself. This closes the review 6 gap: that claim had been "failed" only by
  the `__main__ exits 1` break.

## Acceptance criteria

1. Model passes for sh before the `.py` and for both after; covers Scope item 1; `origin.commit` is the base tip - **pass** (unchanged since review 6; the delta does not touch it).
2. Each batch rank's whole output is fixed; trim-all, trim-none, and reorder fail - **pass** (unchanged).
3. Unknown word counts as high, exactly one stderr line, exit 0 - **pass** (unchanged).
4. `-h`/`--help` are taken as members, exit 0 - **pass** (unchanged).
5. No args or an odd count: exit 2, empty stdout, usage names `batch-risk.py` - **pass** (unchanged).
6. ENG-264 missing-model check passes with the `.sh` gone; the `.sh` is absent and the `.py` present - **pass** (unchanged).
7. Shebang, docstring names the `.py` and no `.sh`, runs via `python3` without the exec bit - **pass**. Lines :80-82 assert the shebang and docstring, :83 now asserts the exec-bit precondition, and :85 asserts the run succeeds.
8. Batch gate and fast path get the batch risk with the `.sh` deleted - **pass** (by the implementer-5 run record; unchanged).
9. Gate and fast-path messages name `batch-risk.py`; no reader breaks - **pass** (unchanged).
10. No prompt or doc statement names `batch-risk.sh`; the upgrade.md list names the `.py` - **pass** (unchanged).
11. Other pre-existing tests keep their assertions; lint, load budget, and allow coverage pass - **pass**. The delta edits no pre-existing assertion: it adds one to a test this branch already changed. `commands.lint` is clean (below).
12. No INVARIANTS.md regressions - **pass**.

## Invariants touched

The delta is one test assertion. Every invariant judged in review 6 still holds: Rules agree across agents,
Plugin paths stay portable, State upgrades are never skipped, No owner answer is lost, and Merging stays gated.

## Mutation record check

I ran `mutation-items.sh check <task checkout> origin/main ENG-299-implementer-5.md ENG-299-implementer-7.md`.
No acceptance-test report exists, so I ran it without `--skip-hash` or `--skip-item`. It exited 0, and its only
output was `skipped tests/acceptance/models/batch-risk.json: unrecognized test file kind`. Review 6 already
checked the model's transitions by reading their `model <id>` rows. I read the new item and claim rows for :83:
the failing line in each is the item's own assertion.

## Lint

`commands.lint` exited 0 in the scratch: bash -n, py_compile, shellcheck -S warning, test_allow_coverage (20 OK),
test_load_budget (8 OK), and migration-check.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `origin/main` has moved to `0e8336a` since the branch's base `c4a1099`. If the branch is rebased before the
  PR opens, `origin.commit` in `tests/acceptance/models/batch-risk.json` should follow the PR's base tip
  (criterion 1).
- The two notes from review 6 still stand:
  - `CONTEXT.md` Key surfaces still names `scripts/batch-risk.sh`. It is a state file; the manager can change it on merge.
  - The gate's warning `issue:` prints the script name twice. That is base behavior, kept by the port.

## Coverage

- I reviewed the delta `7b8d310..1dd6bcd` (`tests/acceptance/test_batch_risk.py`) and the branch-wide
  `--stat`. The delta touches no other file.
- Review 6 reviewed every other file in the branch in full.
- I ran no acceptance tests (the role forbids it). The diff has no UI and `commands.preview` is empty, so there
  was no UI inspection.
- The REPO.md Review checklist (Every diff, Scripts) does not apply to a test-only delta. No `REVIEW.md` exists,
  and no LSP tool was available.

## Verdict
verdict: APPROVE
tip: 1dd6bcddb48fb2b504f5467d430703f92dab3c8e
