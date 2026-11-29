# ENG-184 review 6

Branch `eng-184-rebase-above-hand-merged-pr`, tip `2983fdf42cfd7b46a27001cd86313ef8b6ee1560`, base `origin/main` (a15e37b). Full review (first review of this ticket). Scratch `review-eng-184-rebase-above-hand-merged-pr`.

## Blocking findings

1. `commands/manage.md:1033-1036` - invariant (Rules agree across agents) (text) - Auto-merge exit 0 (`commands/manage.md:1553-1554`) says "reconcile the row per `run` step 0 (Merges), then rebase the open PRs above it (Rebases, the Auto-merge caller)". The Merges step it points to now says "A row that turns `integrated` in this pass ... whose PR has open PRs above it: run Rebases, the reconcile caller". When Auto-merge runs that procedure mid-pass, the row does turn `integrated` in this pass, so read literally the reconcile caller fires too. The PRs above then get rebased twice and get two babysitting starts. The exclusion the sentence gives ("A row already `integrated` before the pass gets no call") only covers a later pass. The parenthetical "(which turns the row first)" assumes 0.2 runs after Auto-merge, but 0.2 is the procedure Auto-merge itself calls. This means the criterion "Auto-merge's own reconcile does not run it twice" is not stated for the same-pass case. Direction: replace the two sentences "A row that turns `integrated` in this pass, including one merged by hand on GitHub, whose PR has open PRs above it: run Rebases, the reconcile caller. A row already `integrated` before the pass gets no call, so Auto-merge's own reconcile of a PR it merged (which turns the row first) is not repeated here." with exactly:
   "A row that turns `integrated` in this pass, including one merged by hand on GitHub, whose PR has open PRs above it: run Rebases, the reconcile caller. A row already `integrated` before the pass gets no call. Auto-merge's reconcile of a PR it merged (Auto-merge exit 0) makes no reconcile call either, since its own Auto-merge caller rebases the PRs above."
   Facts kept: a hand merge is included; the trigger is open PRs above; a row already `integrated` before the pass gets no call; Auto-merge's reconcile is not repeated. Dropped as the defect: "(which turns the row first)".
2. `commands/manage.md:250-252` - invariant (Rules agree across agents) (text) - The pass-context paragraph lists the Rebases routes and says "the push, FIXED, and directed ones end in its babysitting step". The new reconcile caller is a merge route, and it now ends in the babysitting step as a `direct` call (`commands/manage.md:1671-1672`, `:1739-1740`, `:1754`). So this sentence now contradicts Rebases. Ticket Scope asks for statements elsewhere that the new caller makes untrue to be fixed. Direction: replace "the push, FIXED, and directed ones end in its babysitting step" with exactly "the push, FIXED, reconciled-merge, and directed ones end in its babysitting step". Facts kept: the push, FIXED, and directed routes end in the babysitting step.
3. `tests/acceptance/test_pr.py:306` - test - The test name `test_a_branch_with_shell_and_flag_characters_is_one_argument` claims flag characters, but its input branch "feat/$(x);`y`&z'q'#1" has none (no `-` and no `=`). Only shell characters are exercised. A name that claims a check its assertions do not make is always blocking. Criterion 4 reads "characters special to a shell or to `gh` flag parsing". The shell-character input meets it, and a leading `-` is already a usage-error row (`:290-304`). Direction: rename the test to `test_a_branch_with_shell_characters_is_one_argument`. Leave its body and assertions unchanged; they fail on the `eval gh api ...` break at `scripts/pr.sh:155` (implementer record, value `0` before and non-zero after).

## Acceptance criteria

1. Regression test, one PATCH with a string field plus the `set to` line: **pass**. `test_pr.py:268-274` asserts the view call args, exactly one PATCH `-f base=main`, and `(0, "base #57 set to main")`. The precondition holds: the fake's current base is `eng-1-parent`. The implementer's record shows it failing at a15e37b with `(2, '') != (0, 'base #57 set to main')`, the assertion that names the bug.
2. Base already equals the target: **pass**. `:276-279` checks `unchanged`, exit 0, and no PATCH.
3. Failed read, failed PATCH, usage errors: **pass**. `:281-284` covers the failed read (no PATCH, exit 1). `:286-288` covers the failed PATCH (exit 1). `:290-304` is a table over non-numeric pr, zero pr, `-main`, `a..b`, empty branch, and too few or too many arguments (exit 2), then checks that no gh call was made.
4. Shell-special branch reaches gh as one argument: **pass** on behavior (`:306-310`, killed by the `eval` and truncation breaks). The test name overclaims; see finding 3.
5. Retarget through `pr.sh base` in rebase.md Bookkeeping 1 and manage.md Rebases, with no inline `gh api ... base=` left: **pass**. A grep for `base=` across agents/, commands/, pipelines/, references/ and docs/ finds none. The prose matches the `pr.sh` header (`scripts/pr.sh:36-40`).
6. (respec 1) Reconcile caller and its cases: **fail**. The no-open-PR, absent-`headSha`, non-`baseBranch`, and exit-routing cases are stated at `manage.md:1661-1672` and `:1718-1721`. The first worked input (bottom PR merged by hand) yields `integrated`, a retarget of the middle PR, `rebase.sh --merged` over middle and top, and a `direct` start. The second (middle PR merged) yields Needs you with no call. But "Auto-merge's own reconcile does not run it twice" is not stated for Auto-merge's own same-pass call into 0.2 (finding 1). The implementer's base and changed prose record is present (a15e37b) and discriminates.
7. guide.md `PR` row names the outside-merge reconcile and `pr.sh` base, and no statement says Auto-merge is the only merge that triggers a rebase: **pass** (`docs/guide.md:150`; grep of `Rebases`, `Auto-merge path`, and `Auto-merge caller`).
8. Pre-existing `test_rebase.py` assertions unchanged and passing: **pass**. The file is not in the diff. I did not run it (review runs no acceptance tests); the implementer recorded 24 passing.
9. No INVARIANTS.md regressions: **fail** (Rules agree across agents, findings 1 and 2).

## Invariants touched

- Rules agree across agents: **does not hold** (findings 1 and 2). Rebases callers, the babysitting step, the exit 0 bullet, rebase.md Inputs, Bookkeeping, the description, and the guide row otherwise agree.
- Merging stays gated: **holds**. `pr.sh base` only PATCHes `base`, and no `gh pr create`, `ready`, or `merge` call was added.
- Plugin paths stay portable: **holds**. The new calls use `${CLAUDE_PLUGIN_ROOT}/scripts/pr.sh`.
- State upgrades: not touched (no REPO.md field or state format change).

## Contract checks

- `pr.sh base` matches the ticket Scope: the read via `gh pr view --json baseRefName --jq .baseRefName`; `unchanged` with no PATCH; `-f base=` with `--hostname`; one `failed:` line and exit 1; usage exit 2 with no gh call; the header and `usage()` are updated. `pr.sh` is already in the `--with-prs` allow group (`scripts/allow.sh:89`).
- `rebase.sh` changes only its header. The header's claim that `--merged` accepts `<parent>` or `<merged>` as the lowest child's base (`scripts/rebase.sh:29-30`, code at `:191`) backs manage.md's "a child GitHub already re-pointed prints `unchanged`".
- Pre-existing tests edited: none. No test in `test_pr.py` above `BaseTest` changed.
- Mutation record: I checked `mutation-items.sh` output (19 items) against implementer-5's table. The table's line numbers after `:288` are from 8447d1f, where `:289` still existed. `git diff 8447d1f 2983fdf` is that one deleted line, so its `:291/:303/:304/:305/:307/:310/:311` map to tip `:290/:302/:303/:304/:306/:309/:310`. With that mapping every item has a row whose failing line is its own, and the 7-row table is covered by the pr-check, dash/check-ref-format, and argument-count breaks. `test_failed_patch_is_reported` changed after recording only by losing its second assertion. That does not affect the `exit 0` break failing `:288`.
- Out of scope: nothing in the ticket, PROJECT.md, or CONTEXT.md Out of scope is implemented. No open questions.

## Linter

`commands.lint` (bash -n, py_compile, shellcheck -S warning): exit 0, no findings. No LSP tool is available.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- `scripts/pr.sh:147`: `cur=$(gh pr view ... 2>&1)` mixes stderr into `cur` on success. A gh warning on stderr would make the compare miss and send a PATCH that changes nothing, printing `set to` instead of `unchanged`. That is harmless but inaccurate. Footer's read keeps stderr apart (`:166`); `2>"$tmp"` or `2>/dev/null` plus a separate error capture would match it.
- `tests/acceptance/test_pr.py:264-265`: `BaseTest.patches` repeats `FooterTest.patches` (`:167-168`) word for word, and `gh_base` is a near-copy of `FooterTest.gh_pr` (`:142-158`). Moving `patches()` up to `PrCase` would share it.
- `commands/manage.md:1718-1719`: "except on the Auto-merge path, where the stack lost a rung (the Auto-merge and reconcile callers)" names one path and then two callers. "except on the Auto-merge and reconcile paths, where the stack lost a rung" reads cleaner.
- `commands/manage.md:1738-1741`: "...; the reconcile caller is a `direct` call, ...; nor does base-behind" leaves the "nor" clause hanging after a positive clause.

## Coverage

Reviewed every changed file: `scripts/pr.sh`, `scripts/rebase.sh` (header against code), `agents/rebase.md`, `commands/manage.md` (0.2, Auto-merge exit 0, all of Rebases, open-PR pass step 4, the pass-context paragraph), `docs/guide.md`, and `tests/acceptance/test_pr.py`. I read `README.md` for its rebase sentence, which stays true. REPO.md Review checklist: Every diff, Engine prompts, and Scripts were applied; Bot, Hook, and Shared code were not touched. REVIEW.md does not exist. I ran no acceptance tests.

## Required fixes

- [ ] commands/manage.md:1033 - (text) Replace "A row that turns `integrated` in this pass, including one merged by hand on GitHub, whose PR has open PRs above it: run Rebases, the reconcile caller. A row already `integrated` before the pass gets no call, so Auto-merge's own reconcile of a PR it merged (which turns the row first) is not repeated here." with exactly:
  "A row that turns `integrated` in this pass, including one merged by hand on GitHub, whose PR has open PRs above it: run Rebases, the reconcile caller. A row already `integrated` before the pass gets no call. Auto-merge's reconcile of a PR it merged (Auto-merge exit 0) makes no reconcile call either, since its own Auto-merge caller rebases the PRs above."
- [ ] commands/manage.md:252 - (text) Replace "the push, FIXED, and directed ones end in its babysitting step" with exactly "the push, FIXED, reconciled-merge, and directed ones end in its babysitting step".
- [ ] tests/acceptance/test_pr.py:306 - Rename `test_a_branch_with_shell_and_flag_characters_is_one_argument` to `test_a_branch_with_shell_characters_is_one_argument`; body unchanged.

## Verdict
verdict: REQUEST_CHANGES
tip: 2983fdf42cfd7b46a27001cd86313ef8b6ee1560
text-only: no
