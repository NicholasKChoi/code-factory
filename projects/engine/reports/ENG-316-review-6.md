# ENG-316 review 6

Branch `eng-316-simplify-rebases-independent-members`, tip `93394beb88e7bb754821f528fb991236257fe18e`, base `origin/main` (`6fc2736e`). Full review (first review of this ticket). Scratch `review-eng-316-simplify-rebases-independent-members`.

## Blocking findings

1. `agents/simplify.md:15-16` - contract (text) - Inputs says the trailing `base=<lower branch>` field appears "when the member depends on a lower member of the batch". The code (`scripts/gate.py:336-340`) only draws a base from members in this brief (`in_brief[:i]`). On a relaunch, a member that depends on a member below the relaunch range gets no `base=`, even though that member is a lower member of the batch. `test_missing_proof_relaunches_once_then_stops` (`tests/acceptance/test_gate.py:232`) pins exactly this: `eng-2` depends on `eng-1` and its line is `eng-2 <co> trim`. So the sentence contradicts the code. It also differs from the ticket's brief line contract ("when the member has a base in the brief"), which criterion 5 requires Inputs to state. Direction: replace the sentence fragment
   "followed by one trailing field\n`base=<lower branch>` when the member depends on a lower member of the batch (a member with no base\nhas only the three fields)."
   with exactly
   "followed by one trailing field\n`base=<lower branch>` when the member depends on a lower member given in this prompt, the last such\none bottom-up (a member with no base has only the three fields)."
   Facts that must survive: the line form `<branch> <checkout> trim|skip|rebase`; exactly one trailing field; the `base=<lower branch>` form; the field appears only for a dependency on a lower member; a member with no base has only the three fields. Changed: "of the batch" becomes "given in this prompt". Added: "the last such one bottom-up", which matches `base[-1]` at `gate.py:339`.

## Acceptance criteria

1. pass: `test_high_batch_launches_simplify_with_the_members_bottom_up` (`test_gate.py:122`) asserts `eng-2 <co> trim base=eng-1` and a three-field `eng-1`. The base code printed three fields. The implementer's "drop the suffix" break reproduces the base output and fails at :122.
2. pass: `test_base_is_the_member_depended_on_not_the_one_below` (`:132-137`). The top line carries `base=eng-1` and the middle line has no field. The "directly below" break fails at :137.
3. pass: `test_independent_members_carry_no_base` (`:125-129`). Both lines have three fields. The "directly below" break fails at :129.
4. pass: `test_missing_proof_relaunches_once_then_stops` (`:232`, unchanged). The relaunch range is `eng-2` alone, it depends on `eng-1` below the range, and the line has three fields. The "candidates from all members" break fails at :232.
5. fail: the prose scenario itself passes. Base prose is quoted with file and SHA `6fc2736e`, changed prose is quoted, and the changed Trim step 2 rebases only members whose line has `base=` this member's branch, so `eng-b` with no `base=` is never rebased. But the Inputs sentence does not state the Scope contract on relaunch (finding 1). The `gate.py` header ("depends on a lower member of the brief (the last such one)") and the `prs.md` row agree with the contract.
6. pass: only `:122` and `:202` (the `eng-2` line gains `base=eng-1`, both built on `two()` where ENG-2 depends on ENG-1) and the `row` helper's checkout base (setup) were edited. All three are listed in the implementer's report and allowed by the ticket's Tests bullet.
7. pass: see Invariants.

## Invariants touched

- Rules agree across agents: holds apart from finding 1. `gate.py` header, `simplify-proof.py` header, `prs.md` row, and simplify.md Trim step 2 and marks all agree. No other statement of the old "next member up" rule remains in agents/, commands/, pipelines/, references/, docs/ (grep).
- Merging stays gated: holds. No gh call added.
- Plugin paths stay portable: holds. No absolute path added to simplify.md.
- State upgrades: not touched. The base is computed at brief time and `g.d["range"]` still stores `(branch, mark)` pairs.

## Mutation record

`mutation-items.py check <task checkout> origin/main ENG-316-implementer-5.md`: exit 0, no output. No acceptance-test report exists, so no skips. Claim rows exist for each claim in the names of the tests at :125, :132, and :141. Each failing line is the item's own `assertEqual`. `:202` is not listed (the diff pairs it with the identical added line :128), but it has a row anyway.

Bug regression record: the implementer did not run the tests at the base SHA. The record is the "drop the suffix" break, whose output is identical to the base's `"%s %s %s"` brief, and it fails at `:122` on the brief assertion. I accept it as the base-failure record (see notes).

## Lint

`commands.lint` run in the scratch: exit 0 (py_compile, test_allow_coverage 20 OK, test_load_budget 8 OK, migration-check). No findings.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `scripts/gate.py:338-340`: an `update` member whose last bottom-up dependency is a base-only branch, with a member dependency lower down, gets `base=<that member>`. `batch.py` `Walk.base` based it on the base-only branch. The ticket's Scope chose this explicitly ("a dependency that is not a member of the brief names nothing"), and I did not reproduce a reachable batch shape, so this is a note only.
- The three added tests (`test_gate.py:125`, `:132`, `:141`) differ in row count, dependencies, and assertion shape. `ScratchCase` state persists within one method, so a `subTest` table would need a fresh scratch per row. The nearby `StartTest` cases use one method per scenario. I did not file this as a table-convention finding.
- Bug base run: next time, run the regression test at the base SHA itself rather than recording an equivalent mutation.

## Coverage

Reviewed: `scripts/gate.py`, `agents/simplify.md`, `scripts/simplify-proof.py` (header), `references/manage/prs.md`, `tests/acceptance/test_gate.py`. I also read `scripts/batch.py` (`Walk.base`, `decide`) and the gate's `start` and `simplified` paths for the relaunch range. REPO.md checklist: Every diff (no REPO.md field or state format change; plugin paths fine; rules consistency checked), Engine prompts (simplify reads only the brief lines the manager passes from `gate.py` output, so nothing unwritten is read), Scripts (no git or destructive step changed). No UI, so no inspection (`commands.preview` is empty). No LSP was used.

## Required fixes

- [ ] agents/simplify.md:15 - (text) replace "followed by one trailing field `base=<lower branch>` when the member depends on a lower member of the batch (a member with no base has only the three fields)." with exactly:
  "followed by one trailing field `base=<lower branch>` when the member depends on a lower member given in this prompt, the last such one bottom-up (a member with no base has only the three fields)."

## Verdict
verdict: REQUEST_CHANGES
tip: 93394beb88e7bb754821f528fb991236257fe18e
text-only: yes
