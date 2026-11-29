# ENG-177 review 6

Full review of branch eng-177-cut-ci-time, tip 2b7e41a5b81568218704cb7623dde69dafd1004e, against
origin/main (7992c24). Diff: `.github/workflows/ci.yml`, `scripts/ci-shard.py` (new),
`tests/acceptance/test_ci_shard.py` (new).

## Blocking findings

1. `.github/workflows/ci.yml:9` - contract (spec gap) - The concurrency group for a push is
   `${{ github.workflow }}-${{ github.ref }}` (the ref, as the ticket's Scope tells it to be), so every
   push to `main` shares one group. GitHub Actions allows at most one running and one pending run in a
   group. A newer run that enters the group cancels the pending one, whatever `cancel-in-progress` is set
   to. So with run A in progress and run B pending, push C cancels B, and B's commit on `main` never gets
   a CI result. Every `main` run also waits for the previous one to finish, which adds wall time. The
   ticket's goal, "so a push to main is never cancelled", and its unverified assumption ("a
   cancel-in-progress expression that is false for push events never cancels a main run") are both
   false under the group the same sentence prescribes. Owner pushes go straight to `main` and the
   factory squash-merges, so three runs in flight at once is a realistic case. Direction: the spec
   decides the non-PR group term. Keying it on `github.run_id` (each push run gets its own group)
   keeps PR cancellation and never cancels or queues a `main` run. Criterion 6 could then also require
   that the non-PR term is unique per run.
2. `tests/acceptance/test_ci_shard.py:142`, `:143`, `:152`, `:153` - test - No recorded break fails the
   subTest rows or their `assertIsNotNone` assertions. Implementer report 5 only says "rows' own variants
   fail through the same helper" and gives no break and no failing line for these rows. Its workflow
   breaks (literal count, literal index, no call, no matrix, unconditional cancel, no PR term, no block)
   all fail the real-file assertions instead. The rows for those assertions also cite `:136` and `:147`.
   Those were their lines before 2b7e41a removed a line at :127. At the tip, `:136` and `:147` are
   assignments, and the assertions are at `:135` and `:146`. Direction: in the mutate scratch, record one
   break per row whose failure lands on `:143` or `:153`, and re-cite the real-file assertions as `:135`
   and `:146`. Breaks that fail on those rows:
   - `literal count`: write the workflow call as `${{strategy.job-total}}`. The helper still accepts
     it, so `:135` passes, but the row's `replace` becomes a no-op and `:143` fails.
   - `literal index`: the same with `${{strategy.job-index}}`.
   - `no call`: make `shard_call_problem` return `None` at its last line.
   - `no matrix`: drop the `matrix:` check in `shard_call_problem`.
   - `unconditional`: write `${{github.event_name == 'pull_request'}}`, and `:153` fails.
   - `no per-PR term`: write `github.event.pull_request.number||github.ref`.
   - `no block`: make `concurrency_problem` return `None` when the block is missing.
3. `scripts/ci-shard.py:6` - contract (text) - The header says the script "Lists
   tests/acceptance/test_*.py beside this script's repo". The code (`:38-39`) lists them inside the repo
   that holds the script (the parent of `scripts/`), not beside it. Replacement text: "Lists
   tests/acceptance/test_*.py in the repo that holds this script, sorted by name, and prints the module".
   The rest of the sentence stays as written. Facts to keep: the path glob `tests/acceptance/test_*.py`
   and that the list is sorted by name. The facts on the following lines are untouched: module names
   with no directory and no .py, the positions index, index+count, and so on, one per line, a new file
   joining a shard with no other edit, and an empty shard when count exceeds the file count.

## Acceptance criteria

1. Shards are disjoint and complete for every count from 1 to files+2: pass. `test_ci_shard.py:77-83`
   covers it, with a guard at :79 that there are more than 10 files. The record has drop and duplicate
   breaks failing at :83.
2. An added file lands in exactly one shard: pass. `:85-98` uses a scratch copy of the script and adds
   `test_new.py`. The record has failing breaks at :95 and :98.
3. Invalid arguments exit non-zero with empty stdout: pass. 9 rows at `:101-118` (non-integer index and
   count, negative index, zero count, index equal to and above count, missing count, no arguments, extra
   argument). Running the script myself, `ci-shard.py 3 2` exits 2 with the message on stderr.
4. Listed names are valid input to the workflow's invocation: pass. `:120-126` runs `test_verdict`,
   which imports `fixture`, under `PYTHONPATH=<acceptance dir> python3 -m unittest`, from the repo root
   as the workflow does.
5. The shard count is defined once, and the call takes index and count from the strategy context:
   pass on the test (`ci.yml:43`, test `:134-143`). The record gap for the rows is finding 2.
6. The concurrency group has a per-PR term and `cancel-in-progress` is conditioned on a pull request
   event: pass on the test (`ci.yml:8-10`, test `:145-153`). The prescribed group is finding 1.
7. A new PR push cancels the in-progress run and a push to main cancels nothing: unverified. It needs
   live PR runs, and the implementer has none recorded yet. Under the current group, a push to main
   does cancel a pending main run (finding 1).
8. The full CI run passes, with the slowest shard below the base serial step: unverified. It needs the
   pushed PR's runs.
9. Pre-existing tests keep their assertions: pass. The diff only adds files under `tests/` and edits no
   pre-existing test.
10. No INVARIANTS.md regressions: pass (see below).

Chore check: no plugin script behavior changes and no pre-existing test assertion changes. The visible
change is the CI job layout (the `check` job plus 6 `acceptance (n)` checks), which is the ticket's
subject. Branch protection is out of scope.

## Invariants touched

- Merging stays gated (Paths `scripts/**`): holds. `ci-shard.py` makes no gh calls. Every new shard
  check is still covered by `ci-wait.sh`, which runs `gh pr checks --watch --fail-fast` over all
  checks. The babysitter checks the head SHA, so cancelled runs on superseded heads never reach it.
- The other invariants' paths are not touched.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section did not run.

## Non-blocking notes

- `test_ci_shard.py:80-82` starts one subprocess per shard for every count from 1 to 48, about 1,176
  starts of `ci-shard.py`. One start took about 20 ms here, so the test costs about 25 s, all in one
  shard, in a ticket whose goal is cutting CI time. Loading the script's `main` or a pure helper
  in-process with `importlib` (as `test_verdict.py:12-15` loads `verdict.py`) for the cover loop would
  cost about nothing. A subprocess run is still needed for the exit-code and stdout rows.
- `ci-shard.py:25-26` re-raises `ValueError` inside `except` without `from None`. Only the message is
  printed, so this has no effect.

## Coverage

- Reviewed: all three changed files; `scripts/ci-wait.sh`; `agents/babysitter.md` Tick steps;
  `tests/acceptance/test_verdict.py` (header and table style, as a sibling); `scripts/verdict.py` header
  (as a sibling); the full acceptance directory listing (46 entries, every test file named `test_*.py`,
  no subpackages).
- `commands.lint`: pass. `shellcheck` was present or skipped as the command defines, and it does not
  cover `.py` files or YAML.
- Mutation items: `mutation-items.sh` printed 23 items. All except those in finding 2 have a matching
  row with a failing line of their own (`:24` via the exit-code break, `:79`, `:83`, `:95`, `:98`,
  `:116-118`, `:122`, `:126`).
- Review checklist: Every diff: no REPO.md field or format change. The CI behavior prose goes under the
  ticket's On merge entry, and no state migration is needed. Scripts: the usage header matches
  `parse()` and the exit codes (0 and 2). There are no git commands and no destructive steps, and the
  script does not run under systemd. Engine prompts, Bot, and Hook: not touched.
- No UI and `commands.preview` is empty, so no UI inspection ran. I ran no acceptance tests. Live CI
  behavior (criteria 7 and 8) could not be reviewed before the PR exists.

## Spec gaps

- Ticket Scope prescribes the concurrency group's non-PR term as "the ref for pushes to main". GitHub
  Actions keeps at most one running and one pending run per group, and cancels the pending one when a
  newer run arrives, so that group cancels pending main runs and serializes main CI. That contradicts
  "so a push to main is never cancelled" and the matching unverified assumption. The spec must pick a
  non-PR term unique per run, such as `github.run_id`, and may extend criterion 6 to check it
  [mechanical]

## Verdict
verdict: NEEDS_SPEC
tip: 2b7e41a5b81568218704cb7623dde69dafd1004e
