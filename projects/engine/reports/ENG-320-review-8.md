# ENG-320 review 8

- Ticket: ENG-320 (Bug, high risk), first review, full diff `origin/main...HEAD`
- Branch: `eng-320-rebase-awaiting-merge-failed`, tip `619896b1ffbcaf181c75af22ea1801d79315aff0`
- Scratch: `review-eng-320-rebase-awaiting-merge-failed` (removed after this report)

## Blocking findings

None.

## Acceptance criteria

1. pass. `test_reconcile.py:425` covers merge-failed DIRTY and BEHIND (selected), CLEAN, no decline, another class, merge-failed then another class, another PR's decline, cleared by `(merged)` and by `(closed)`, and the dedupe (not selected). The base run in the implementer's record fails at `test_reconcile.py:442` on the merge-failed rows.
2. pass. `test_reconcile.py:451` selects `in_review` with a merge-failed decline, a checks-failed decline, and no decline, and does not select `draft` or `tested`. `test_selection` is unchanged.
3. pass. `test_rebase.py:751`, first half: `pushed B <new> from <old>`, `action: resync B`, the rebased subjects, and the head recorded in `checkpoint.json`. The push path is still `push.py` with a lease and is unchanged. The base fails at `:755` (`graph row status is 'awaiting_merge', not in_review`).
4. pass. In `test_rebase.py` CallerTest refusal table (`:790-800`), each row asserts exit 4, `action: needs-you`, unchanged refs, and a byte-equal `checkpoint.json`. The rows are: no decline, another class, merge-failed then another class, cleared by `resolved:`, pr `7a`, and unreadable logs (a directory named `run-*.md`). In the record, break B2 (decline check dropped) fails the no-decline and other-class rows, and B5 (resolved ignored) fails the cleared row.
5. pass. `test_rebase.py:751`, second half: exit 3, `action: rebase-agent one-pr B`, refs unchanged, and the `conflict B: ...` line.
6. pass. `models/rebase.json` adds `fork-merge-failed` (`impls: ["py"]`, to `f-recorded`) and four `refuse-awaiting-*` refusals on both impls, and keeps `refuse-awaiting` (no decline) on both. The implementer's run shows 135 model tests OK. I read the model but did not run it.
7. pass. I read the prose. `agents/rebase.md:32-35` states the merge-failed exception. The `reconcile.py` header (`:57-63`) and the `rebase.py` header (`:43-49`, `:85-87`) state the same rule. `references/manage/merge.md:43` replaces the stale example. A grep of `agents/ commands/ references/ pipelines/ docs/` finds no remaining `in_review`-only statement next to behind, fork, refus, or force.
8. pass. `test_rebase.py:983-985`: each `PORT_ONLY_STATEMENTS` pair must occur once on its side before both are replaced by a placeholder. The rest is compared in full, and the record's H985 break (an exit-code statement outside the rewritten text) fails it.
9. pass. These pre-existing test edits only add things:
   - the ForkTest status table gains rows;
   - the CallerTest refusal table gains rows;
   - `selected` gains `draft`, whose default `True` equals `pr()`'s default;
   - `ForkCase.standalone` gains `pr` and `declines`, whose defaults keep the old behavior;
   - the model gains entries;
   - the header test follows the Scope rule.

   No expected value of an existing row changes (see the whitespace note below).
10. pass. See the invariants below.

### Bug regression record

It is present and correct. At base `37c86046`, the new tests fail on the assertions that name the bug: `test_reconcile.py:442` and `:446`, `test_rebase.py:755` and `:533`, and the model's `test_py_fork_merge_failed` (exit 4 != 0). None of these failures is a setup failure.

### Mutation record

`mutation-items.py check <task checkout> origin/main ENG-320-implementer-7.md` exits 0 and prints nothing about items. It only notes that it skipped `models/rebase.json` as an unrecognized test file kind. The implementer's extra table covers those model transitions.

I read every claim row. Each failing `file:line` is an assertion that checks its claim:
- `:442` is the subTest assertion.
- `:446-449` are the four assertions of the moved-row test.
- `:456-458` are the in_review, draft, and tested assertions.
- `:533` and `:536` are the push and refusal branches.
- `:816` is the refusal exit assertion.

Each named-choice test has a rejected-alternative break: latest versus any merge-failed line, a bare number versus any cell, status after step 3 versus before, and any milestone versus standalone only.

## Invariants touched

- **Merging stays gated**: holds. The diff adds no `gh pr create`, `ready`, or `merge` call. The new path force-pushes only through the existing `push.py` lease path, and only for a PR whose latest decline is merge-failed. `merge.py run` is reached only after Auto-merge qualified the PR.
- **Rules agree across agents**: holds. The rule is the same in `reconcile.py`, `rebase.py`, `agents/rebase.md`, and `merge.md`. `manage.md:662` and `prs.md:173` name the `behind` line without the status rule. `rebases.py` and `batch.py` carry no `in_review`-only behind or fork rule.
- **Plugin paths stay portable**: holds. `agents/rebase.md` gains no path.

## Implementer's flagged decision

You asked whether it matters that `merge.py run` also logs merge-failed before `gh pr ready` (prepare failure, base-read failure, no baseBranch, base mismatch). This is acceptable as written; it is a note, not rework:
- The ticket's Scope rule is exact: "exactly when `declines.latest` for its PR is class `merge-failed`". The code implements exactly that.
- Every merge-failed path, including the four pre-ready ones, runs only after Auto-merge qualified the PR for merge. A merge is a stronger action than a rebase onto the base, so the factory has already decided the PR's fate.
- With `humanReviewSignal: undraft`, a pre-ready merge-failed on an `awaiting_merge` row means a human un-drafted a PR that Auto-merge then chose to merge. Rebasing it so that merge can succeed is consistent with that choice.
- The base-mismatch pre-ready case cannot reach a fork push: `rebase.py` `check_prs` refuses a PR whose base is not `<parent>`.
- The headers claim only "comes only from Auto-merge's own merge attempt (`merge.py run`), so it marks a PR Auto-merge chose to merge". That holds.

The ticket's Cause sentence ("exists only after Auto-merge ... ran `gh pr ready` then `gh pr merge`") is slightly imprecise, but it is rationale, not a criterion. If the owner wants only post-ready failures to authorize a force push, that is a new ticket that splits the class.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Lint

`commands.lint`, run in the scratch through `run-command.py`, exits 0 with no findings:
- `bash -n`
- `py_compile`
- shellcheck
- `test_allow_coverage` (20 OK)
- `test_load_budget` (8 OK)
- `migration-check.py`

## Non-blocking notes

- `tests/acceptance/test_rebase.py:802` (`"no row":(`) and `tests/acceptance/models/rebase.json:138` (`"refuse-unexpected-tip","from"`) each drop a space from a pre-existing line the ticket does not otherwise touch. They are cosmetic stray edits with no assertion change. Tech-lead can restore the space before pushing.
- `agents/rebase.md:35` (128 chars) and `tests/acceptance/test_rebase_model.py:16` (about 165 chars) were not rewrapped to the paragraph's width (about 100). They are cosmetic.
- `agents/rebase.md:32-34` asks the rebase agent to judge "an `awaiting_merge` row whose PR's latest decline is `merge-failed`" but names no way to read it. Here is the path:
  - `rebase.py` runs `check_prs` before `check_graph`, so a non-refusal exit 4 such as a PR base mismatch or an unlisted stacked PR can arrive before the graph rule ran.
  - Reconcile selects an `awaiting_merge` row only with a merge-failed latest decline, so the agent would in practice see the right state.
  - Pointing at `merge.py open` (which prints each open latest decline) would remove the guesswork. I found no reachable scenario where the agent ends up pushing wrongly, so this is not a finding.
- Downstream of criterion 5: when the rebase agent aborts a base-behind conflict on an `awaiting_merge` + merge-failed row, `rebases.py` sets the row to `rework`, as it does for `in_review`. After the rework the PR is still un-drafted, so reconcile step 3 moves it back to `awaiting_merge`. This is consistent with the ticket's "same as an `in_review` row".
- The `reconcile.py` `except OSError` around `declines.latest` (`:412-415`) is reachable only by a race. `read_logs` already exits 2 on an unreadable run log earlier in `run`. It is harmless, and the header claim it backs is true.

## Coverage

- Files reviewed, every file in the diff:
  - `scripts/reconcile.py`
  - `scripts/rebase.py`
  - `agents/rebase.md`
  - `references/manage/merge.md`
  - `tests/acceptance/test_reconcile.py`
  - `tests/acceptance/test_rebase.py`
  - `tests/acceptance/test_rebase_model.py`
  - `tests/acceptance/models/rebase.json`
- Context read for the review:
  - `scripts/declines.py` (`latest`, CLASSES and RETRYABLE)
  - `scripts/merge.py` (`Run.main`, the decline header)
  - `scripts/rebases.py` header (behind route, ABORTED leading to rework)
  - `references/manage/prs.md` Rebases
  - `commands/manage.md` reconcile table
- `REPO.md` Review checklist:
  - Every diff: no REPO.md field, state format, or layout change; no plugin path added; the rules-agree grep is done.
  - Engine prompts (`agents/`, `references/`): the step is still run by the rebase agent from `rebases.py`, needs no new input, and asks no question.
  - Scripts: the usage headers match the exit codes (reconcile `Usage` gives exit 2, the rebase refusal gives exit 4). The diff adds no git command and no destructive step.
- The spec-checklist items that apply (Contracts, Scope, Naming, and the Engine invariants for agents, references, and scripts) all pass. The `impls` key in the model file is the CONTEXT.md Key surface, used as documented.
- I ran no acceptance or model tests (the review rule). Their results come from the implementer's record.
- UI inspection was not run: the diff has no browser UI and `commands.preview` is empty.
- The `LSP` tool is not available. I checked callers by grep: `check_graph` and `merge_failed` have one call site each.

## Verdict
verdict: APPROVE
tip: 619896b1ffbcaf181c75af22ea1801d79315aff0
