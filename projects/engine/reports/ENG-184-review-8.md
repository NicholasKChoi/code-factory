# ENG-184 review 8

Branch `eng-184-rebase-above-hand-merged-pr`, tip `7d5c8ed72377e882510f305a288e2695293957a1`, base `origin/main` (a15e37b, still the merge base). This is a full review after Rework 1, which fixed the three findings from review 6 at tip 2983fdf. Scratch: `review-eng-184-rebase-above-hand-merged-pr`.

## Rework 1 fixes

All three Required fixes from review 6 landed exactly as written, and the rework touches nothing else (`git diff 2983fdf..7d5c8ed` is 3 lines):

- `commands/manage.md:1034-1035`: the replacement text is applied verbatim. Every fact it had to keep survived: a hand merge counts, the trigger is open PRs above the merged PR, a row already `integrated` before the pass gets no call, and Auto-merge's reconcile is not repeated. The defect "(which turns the row first)" is gone. The new sentence now agrees with Auto-merge exit 0 (`:1552-1553`), whose own Auto-merge caller rebases the PRs above.
- `commands/manage.md:252`: now reads "the push, FIXED, reconciled-merge, and directed ones end in its babysitting step". This agrees with `:1738-1739` and `:1753`.
- `tests/acceptance/test_pr.py:306`: renamed to `test_a_branch_with_shell_characters_is_one_argument`. The body is unchanged.

## Blocking findings

None.

## Acceptance criteria

1. Regression test: one PATCH carrying a string field, plus the `set to` line. **pass**. `test_pr.py:268-274` checks:
   - the view call's args;
   - exactly one PATCH with `-f base=main` and `--hostname`;
   - the result `(0, "base #57 set to main")`.

   The precondition holds: the fake's current base is `eng-1-parent`. Implementer-5 recorded the test failing at a15e37b with `(2, '') != (0, 'base #57 set to main')`, which is the assertion that names the bug.
2. Base already equals the target. **pass**. `:276-279` checks that `unchanged` is printed, exit 0, and no PATCH is sent.
3. Failed read, failed PATCH, and usage errors. **pass**.
   - Failed read: `:281-284` checks no PATCH, the one `failed:` line, and exit 1.
   - Failed PATCH: `:286-288` checks exit 1 and the `failed:` line.
   - Usage errors: `:290-304` is a table of seven rows: non-numeric pr, zero pr, `-main`, `a..b`, empty branch, too few arguments, too many arguments. Each row expects exit 2, and the test then checks that no `gh` call was made.
4. A shell-special branch reaches `gh` as one argument. **pass**. `:306-310` fails under the `eval` break and the truncation break. The test name now matches what it checks.
5. The retarget goes through `pr.sh base` in `agents/rebase.md` Bookkeeping 1 and in the `commands/manage.md` Retarget step (`:1689-1693`). **pass**. No inline `gh api ... base=` is left. The prose matches the `pr.sh` header at `scripts/pr.sh:36-40`.
6. (respec 1) The reconcile caller and its cases. **pass**.
   - Each case is stated on its own line at `manage.md:1660-1671`: no open PR above makes no call; a merged PR whose base was not `baseBranch` goes under Needs you with no `pr.sh base` and no `rebase.sh` call; an absent `headSha` launches the rebase agent for the whole stack; otherwise the retarget step runs, then `rebase.sh --merged`, a `direct` babysitting caller.
   - A row already `integrated` before the pass gets no second rebase, and neither does a row Auto-merge itself reconciled (`:1034-1035`). This now covers the same-pass case review 6 raised.
   - Exits are routed as the Auto-merge caller's are (`:1717-1727`).
   - Worked input 1 (the bottom PR merged by hand) gives: row `integrated`, the middle PR re-pointed, `rebase.sh --merged` over the middle and top PRs, and a `direct` start.
   - Worked input 2 (the middle PR merged) gives: Needs you, with no retarget and no `rebase.sh` call.
   - The implementer-5 record quotes the base prose at a15e37b and the changed prose, and it discriminates between them. Implementer-7 quotes the reworded sentence.
7. The `docs/guide.md` `PR` row names the outside-merge reconcile and `pr.sh` base re-pointing, and nothing still says Auto-merge is the only merge that triggers a rebase. **pass**. See `docs/guide.md:150`. I grepped `Rebases`, `Auto-merge caller`, and `reconcile caller` across `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/guide.md`.
8. Pre-existing `test_rebase.py` assertions are unchanged and pass. **pass** on the first half: the file is not in the diff. I did not run it, since review runs no acceptance tests; implementer-5 recorded it passing.
9. No INVARIANTS.md regressions. **pass**.

## Invariants touched

- **Rules agree across agents: holds.** These statements of the rule all agree:
  - the pass-context paragraph (`:250-252`);
  - 0.2 Merges (`:1030-1035`);
  - Auto-merge exit 0 (`:1552`);
  - the Rebases intro, callers, Retarget step, exits, agent inputs, and babysitting step;
  - `agents/rebase.md`: its description, Inputs, and Bookkeeping 1;
  - the guide row.
- **Merging stays gated: holds.** `pr.sh base` only PATCHes `base`. The diff adds no `gh pr create`, `ready`, or `merge` call.
- **Plugin paths stay portable: holds.** The new calls use `${CLAUDE_PLUGIN_ROOT}/scripts/pr.sh`.
- **State upgrades: not touched.** No REPO.md field or state format changes.

## Contract checks

- **`pr.sh base` against ticket Scope.** It matches:
  - the read is `gh pr view --json baseRefName --jq .baseRefName`;
  - `unchanged` is printed with no PATCH;
  - the PATCH is `-f base=` with `--hostname`;
  - a failure prints one `failed:` line and exits 1;
  - a usage error exits 2 with no `gh` call;
  - the header and `usage()` are updated;
  - `pr.sh` is already in the `--with-prs` allow group.
- **`rebase.sh`.** Only its header changes, and it is consistent with the code.
- **Pre-existing tests edited.** None. Only `BaseTest` is new.
- **Mutation record.**
  - `mutation-items.sh` on `origin/main..HEAD` prints the same 19 items as at 2983fdf.
  - The only change since is the rename at `:306`. It changes no test body and no code under test, so implementer-5's table still stands.
  - Implementer-5 recorded its line numbers at 8447d1f, before one deleted line. With that one-line mapping (its `:291/:303/:304/:305/:307/:310/:311` are tip `:290/:302/:303/:304/:306/:309/:310`), every item has a row whose failing `file:line` is the item's own.
- **Scope.** Nothing out of scope is implemented, and no open question is answered with an invented constant.
- **Bug type.** The regression record is present. The fix lands at the cause the ticket's Context names: 0.2 had no Rebases caller, and the retarget was not scripted.

## Linter

`commands.lint` (bash -n, py_compile, shellcheck -S warning) exited 0 with no findings. No LSP tool is available.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

These carry over from review 6 and are still open:

- `scripts/pr.sh:147`: `cur=$(gh pr view ... 2>&1)` mixes stderr into `cur` when the read succeeds.
  - Effect: a `gh` warning on stderr would make the compare miss. `pr.sh` would then send a PATCH that changes nothing and print `set to` instead of `unchanged`. That is harmless but inaccurate.
  - The footer read keeps stderr apart (`:166`).
- `tests/acceptance/test_pr.py:265-266`: `BaseTest.patches` repeats `FooterTest.patches` word for word, and `gh_base` is close to a copy of `FooterTest.gh_pr`. Moving `patches()` up to `PrCase` would let both share it.
- `commands/manage.md:1717-1718`: "except on the Auto-merge path, where the stack lost a rung (the Auto-merge and reconcile callers)" names one path, then two callers.
- `commands/manage.md:1737-1740`: the "nor does base-behind" clause now follows a positive clause about the reconcile caller, so the "nor" has nothing to attach to.

## Coverage

- **Files reviewed:** every changed file:
  - `scripts/pr.sh`;
  - `scripts/rebase.sh` (header read against the code);
  - `agents/rebase.md`;
  - `commands/manage.md`: 0.2, Auto-merge exit 0, all of Rebases, and the pass-context paragraph;
  - `docs/guide.md`;
  - `tests/acceptance/test_pr.py`.
- **REPO.md Review checklist:** I applied Every diff, Engine prompts, and Scripts. Bot, Hook, and Shared code are not touched by the diff.
- **Not available:** REVIEW.md does not exist.
- **Not run:** no acceptance tests or mutations, per review's rules.

## Verdict
verdict: APPROVE
tip: 7d5c8ed72377e882510f305a288e2695293957a1
