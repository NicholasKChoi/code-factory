# ENG-177 review 10

Full review of branch eng-177-cut-ci-time, tip 70d08151970fc6a0000848254f138bec40279ce1, against its
base 7992c24 (merge-base with origin/main; origin/main has since moved to a15e37b, and the branch is not
rebased). This is not delta mode: my last review (6) of this ticket was a NEEDS_SPEC bounce, not an
approval. Diff: `.github/workflows/ci.yml`, `scripts/ci-shard.py` (new), `tests/acceptance/test_ci_shard.py`
(new). The rework since 2b7e41a: the concurrency group's non-PR term `github.ref` -> `github.run_id`, the
header line 6 rewording, in-process loading for the cover test, and a new "ref as non-PR term" row.

## Blocking findings

None.

## Review 6 findings

1. Concurrency group non-PR term (spec gap): fixed after re-spec 2. `ci.yml:9` is now
   `${{ github.workflow }}-${{ github.event.pull_request.number || github.run_id }}`, so each push run
   gets its own group and is never queued or cancelled. PR runs share a group per PR number, and
   `cancel-in-progress` (`:10`) is true only for `pull_request`.
2. Row break records: fixed. Implementer report 9 records one break per row of both Workflow tables,
   each failing at `:159` or `:170`, and cites the real-file assertions at `:151` and `:162`.
3. Header text: fixed. `ci-shard.py:6` matches the ticket's prescribed sentence, and every fact on the
   other lines is unchanged.

## Acceptance criteria

1. Shards are disjoint and complete for every count from 1 to files+2: pass. `test_ci_shard.py:93-99`,
   with a guard at `:95` that there are more than 10 files, now in-process via `in_process_names`
   (`:31-39`). The record has drop, double-list, `.py` name, and narrowed-glob breaks failing at `:99`.
2. An added file lands in exactly one shard: pass. `:101-114` uses a scratch copy of the script, and
   the record has breaks failing at `:111` and `:114`.
3. Invalid arguments exit non-zero with empty stdout: pass. 9 rows at `:117-134`. I ran
   `ci-shard.py 6 6` myself: exit 2, message on stderr, nothing on stdout.
4. Listed names are valid input to the workflow's invocation: pass. `:136-142` runs `test_verdict`
   (which imports `fixture`) with `PYTHONPATH=<acceptance>` and `python3 -m unittest` from the repo
   root, which is the form `ci.yml:45` uses.
5. The shard count is defined once, and the call takes index and count from the strategy context:
   pass. `ci.yml:35` is the only shard list and `:43` passes `strategy.job-index`/`strategy.job-total`.
   The test at `:150-159` fails on a literal count, a literal index, no call, or no matrix.
6. The concurrency group has a per-PR term, a `github.run_id` non-PR term, and a pull-request-conditioned
   `cancel-in-progress`: pass. `concurrency_problem` (`:76-89`) checks all three, and the rows at
   `:163-170` cover an unconditional cancel, no PR term, ref as the non-PR term, and no block.
7. A new PR push cancels the in-progress run and a push to main cancels nothing: unverified. It needs
   live runs on the pushed PR; the implementer has recorded none yet (report 9, Not done).
8. The full CI run passes, with the slowest shard below the base serial step: unverified, for the same
   reason.
9. Every subTest row and real-file assertion has a recorded failing break: pass. See Coverage,
   Mutation items.
10. Pre-existing tests keep their assertions: pass. The diff edits no pre-existing test file.
11. No INVARIANTS.md regressions: pass (see below).

Chore check: no plugin script behavior changes and no pre-existing test assertion changes. The CI job
layout change is the ticket's subject.

## Invariants touched

- Merging stays gated (Paths `scripts/**`): holds. `ci-shard.py` is read-only and makes no gh calls.
  Every new `acceptance (n)` check is still covered by `ci-wait.sh`'s `gh pr checks --watch`. A
  cancelled run is on a superseded head, which the babysitter (it checks the head SHA) never reads.
- Rules agree across agents, State upgrades, No owner answer lost, Plugin paths portable: paths not
  touched. No REPO.md field changes; the CI behavior prose is the ticket's On merge entry.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section did not run.

## Non-blocking notes

- `test_ci_shard.py:31-34` re-executes the script module on every call, about 1,176 times for the
  cover loop. That still takes about 3 s (report 9). Loading the module once at import time, as
  `test_verdict.py` loads `verdict.py`, would match its sibling and cut the cost to nothing.
- Implementer report 9's row for `:38` also lists "in-process `assert code == 7`", which edits the test
  rather than production code. The same row's production break (`return 0` -> `return 3` in `main`)
  fails `:38` through the cover test, so the item is covered.
- `ci-shard.py:6` is about 106 characters, longer than the header's other lines. The ticket prescribes
  this wording, and no lint rule checks line length.
- `ci-shard.py:25-26`: the `ValueError` is re-raised without `from None`. This has no effect, because
  only the message is printed (carried over from review 6).

## Coverage

- Reviewed all three changed files in full, plus the rework delta `2b7e41a..HEAD`. I compared against
  `tests/acceptance/test_verdict.py` (in-process load sibling) and the review 6 context
  (`scripts/ci-wait.sh`, babysitter Tick steps).
- There is no `REVIEW.md` at the repo root.
- `commands.lint`: pass (exit 0) in the scratch. It does not cover YAML.
- Mutation items: `mutation-items.sh <scratch> 7992c24` printed 25 items (`:27`, `:38`, `:93`, `:95`,
  `:97`, `:99`, `:101`, `:111`, `:114`, `:116`, `:129`, `:132-134`, `:136`, `:138`, `:142`, `:150`, `:151`,
  `:158`, `:159`, `:161`, `:162`, `:169`, `:170`). Each one has a row in implementer report 9's Mutation
  checks with a failing line of its own. The `:95` guard is a data precondition, so the guard's
  threshold was the break. I ran no mutations.
- Review checklist: Every diff found no REPO.md field or format change, so no migration is needed.
  Scripts: the usage header matches `parse()` and the exit codes 0 and 2. The script runs no git
  commands, has no destructive steps, and does not run under systemd. The workflow's
  `modules=$(...)` assignment fails the step on a non-zero exit under Actions' default `bash -e`.
  Engine prompts, Bot, and Hook: not touched.
- No UI changed and `commands.preview` is empty, so no UI inspection ran. I ran no acceptance tests.
  Live CI behavior (criteria 7 and 8) cannot be reviewed until the PR exists.

## Verdict
verdict: APPROVE
tip: 70d08151970fc6a0000848254f138bec40279ce1
