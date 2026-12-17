# ENG-237 review 8

- Ticket: ENG-237 (Bug, risk high). Branch `eng-237-rebase-conflicting-milestone-prs`, tip `4a360804353aa734ebd0da4734e9427e2f14bbfc`.
- Base: `origin/main` f0f3f8999136cfa79d710e14ca5d253ca4ddb023 (the merge base; ENG-234, ENG-236, and ENG-238 are in it). This is a full first review, not delta mode.
- Scratch: `review-eng-237-rebase-conflicting-milestone-prs`.

## Blocking findings

None.

## Acceptance criteria

1. **pass.** `scripts/rebase.sh:217-223` no longer reads the milestone. It still needs exactly one row (`:220`) and status `in_review` (`:223`). `test_rebase.py:404` runs for milestones `none` and `M1` and asserts exit 0. It also asserts that `main~1..B` is `m2 b1 b2` and checks the `pushed` line. The implementer's Bug regression record shows subtest `[M1]` failing at the base on `:410` with `4 != 0 : base-mismatch B: graph row milestone is 'M1', not none`. That is the assertion that names the bug, so it is not a setup failure.
2. **pass.** `test_rebase.py:414` runs each refusal row for both milestones: `awaiting_merge`, CLEAN, UNKNOWN, and DRAFT. It asserts exit 4, unchanged refs, and the same cause text. The "no row" case runs once, because a branch with no row has no milestone. More than one row is covered by `:514` and a stacked PR by `:526`, both for both milestones. Mutations B-mst (milestone rows skip the status check) and B-sa (standalone rows refused) both fail the test, so a different treatment in either direction is caught.
3. **pass.** `test_rebase.py:465` asserts the same exit 3, the same `^conflict B: .*s\.txt; unprocessed above: none$` line, unchanged refs, and a removed scratch for `none` and `M1`.
4. **pass.** I read every listed site at the tip:
   - `commands/manage.md` at :252, :985, :1184, :1237 (step 0.4 UNKNOWN), :1243 (step 0.5), :1306 (merge step 1), :1364, :1969, :2003, :2104, and :2110.
   - `agents/rebase.md` description and its two base-behind bullets.
   - `docs/guide.md` :151 and :300.
   - `README.md` :49.
   - `commands/init.md` :184.
   - `commands/upgrade.md` :51 and :63.
   - The headers of `scripts/rebase.sh` (opening sentence and step 3), `scripts/allow.sh` :12, and `scripts/pass-context.sh` :15.

   Each now covers a milestone PR whose row is `in_review`. A search of `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and the `scripts/drive-loop.sh` comments found no remaining claim that base-behind rebasing is standalone-only. The hits left are ENG-236's `merge.sh refresh` text (`docs/guide.md:151` "checks-failed standalone PR" and `:497`), which Scope keeps as is.
5. **pass.** `test_load_budget.py` passes as part of `commands.lint`. `commands/manage.md` is 176502 bytes against `MANAGE_LIMIT = 180000`, and the diff does not touch `tests/acceptance/test_load_budget.py`.
6. **pass.** No INVARIANTS.md regressions (see below).

## Invariants touched

- **Rules agree across agents: holds.**
  - The step 0.5 selection, the merge step 1 restatement, the 0.4 UNKNOWN hold-back, the Rebases caller refusal sentence, `agents/rebase.md`, `docs/guide.md`, and the script all say any milestone.
  - All of them keep the `awaiting_merge` exclusion and the stack refusal.
  - The `(rebase)` rework path for an aborted conflict reads the same in Rework kinds (:985) and Rebases (:2104).
- **Merging stays gated: holds.** There is no new `gh pr create`, `ready`, or `merge` call. The force push is still gated by the `in_review` row, the DIRTY/BEHIND state, the stack check, and the `--expect` lease.
- **Plugin paths stay portable: holds.** No plugin paths were added.

## Contract checks

- **spec-checklist:**
  - Key surface names are unchanged.
  - Nothing Out of scope is implemented: `agents/babysitter.md` and ENG-236's refresh selection are untouched.
  - No invented constants.
  - Engine-invariant items: see Invariants touched.
- **Pre-existing tests edited:** every edit falls under Scope's Tests bullet. The `milestone` refusal row became accepted cases, and the other refusal rows keep their regexes and exit codes while now also running for `M1`. The ForkTest docstring change is not an assertion change.
- **Mutation record:**
  - `mutation-items.sh` over `origin/main..HEAD` prints `at 4a360804353aa734ebd0da4734e9427e2f14bbfc 2663a8e90b9bdaa4`, the same hash the newest implementer report quotes. There is no acceptance-test report for this ticket.
  - Each of the 10 items it prints (5 tests at :404, :414, :465, :514, :526 and 5 row items at :406, :428, :467, :516, :528) has a row.
  - Each name claim has a claim row: "of any milestone" in both directions, "only an in_review row", "reading dirty or behind", "is pushed", "lands ... on the new base", "its own commits", "is reported", "pushes nothing", "removes the scratch", "two graph rows", and "stacked above".
  - Each failing `file:line` is an assertion inside that item that checks the claim. Examples: B-norow fails at :439 on the cause regex, B-conpush at :472 on the refs, B-keep at :475.
  - The rejected alternative (B-ms, the base's behavior) is among the breaks.
  - The "aborts" claim, which no break could fail, was removed from the name rather than left untested.
- **Bug type:** the fix is at the cause the ticket's Context names: the `rebase.sh` graph-row check plus the `manage.md` pre-filter. A runnable regression test is recorded failing at the base.
- **Script correctness:** `graph.sh list branch status` prints `id<TAB>branch<TAB>status` (`graph.sh:7`). So `awk '$2 == b'` still matches the branch, and `read -r _ _ row_status` takes the status. An empty status cell still refuses with exit 4. A failed graph read still stops with exit 1 before any push (`:217-218`). Nothing destructive now runs on an unchecked output.

## Linter

`commands.lint` (the full chain) passed with exit 0 in the scratch: `bash -n`, `py_compile`, `shellcheck -S warning`, allow coverage (19 tests), load budget (4 tests), and `migration-check.sh`.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this step was skipped.

## Conventions

- The new per-milestone loops (`for milestone in MILESTONES: with self.subTest(...): self.setUp(); self.standalone(...)`) follow the sibling `test_scratch_checkout_is_removed_on_every_exit` (`test_rebase.py:497-500`).
- Setup goes through the existing `standalone()` builder, and the refusal cases stay one table (`:415-439`).
- The script edit keeps the file's `stop <kind> <code>` style.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- `scripts/refresh.py:55` still refuses non-`none` milestone rows (`merge.sh refresh`, ENG-236). The ticket explicitly keeps that selection `milestone=none`, so a milestone PR that is checks-failed and not behind gets no base merge. This is a possible follow-up, not this ticket's scope.
- Unverified: I did not trace whether `next.sh` or the gate order runs a `(rebase)` rework on a milestone row as promptly as on a standalone one (manage.md :961 says the implementer runs at the next gate step). The ticket asserts the path is the same, and the prose does not distinguish the two.
- `manage.md:2001-2003` lists the script's base-behind refusals but leaves out the row-count refusal. That omission is pre-existing and the diff did not introduce it.

## Coverage

- **Files reviewed:** all 10 changed files: `scripts/rebase.sh`, `tests/acceptance/test_rebase.py`, `commands/manage.md`, `agents/rebase.md`, `docs/guide.md`, `README.md`, `commands/init.md`, `commands/upgrade.md`, `scripts/allow.sh`, `scripts/pass-context.sh`.
- **Also read:** `graph.sh` list output, the `manage.md` reconcile (0.2, 0.4, 0.5), the Lean rows, Mode `merge` step 1, the Rebases base-behind caller and outcomes, and Rework kinds.
- **REPO.md Review checklist:** Every diff, Engine prompts, and Scripts all applied.
- **Not run:** I ran no acceptance tests, per my role. I judged `test_rebase.py` from reading it and from the implementer's single-file run (24 OK) and mutation record.

## Verdict
verdict: APPROVE
tip: 4a360804353aa734ebd0da4734e9427e2f14bbfc
