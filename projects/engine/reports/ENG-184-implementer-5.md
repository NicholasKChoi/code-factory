# ENG-184 implementer report 5

Ticket ENG-184, branch `eng-184-rebase-above-hand-merged-pr`, tip `2983fdf42cfd7b46a27001cd86313ef8b6ee1560`, base `main` (a15e37b4c77ebbe2f33e98f2541e98126a225aa7).
Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-184-rebase-above-hand-merged-pr`

## Files touched
- `scripts/pr.sh`: new `base` subcommand, header and `usage()` updated; arg validation (count, numeric pr, `-` prefix, `git check-ref-format --branch`).
- `scripts/rebase.sh`: header only; `--merged` also serves a reconcile of a merge made outside the manager.
- `agents/rebase.md`: Bookkeeping 1 calls `pr.sh base`; description, launch line and bookkeeping bullet name the reconcile path.
- `commands/manage.md`: `run` 0.2 (batched read gains `baseRefName`; `headSha` kept as old tip; reconcile caller trigger), Rebases (intro, reconcile caller with its cases, Retarget step, exit 0 bullet, babysitting step and `direct`, agent-pass line).
- `docs/guide.md`: `PR` row (reconcile of an outside merge, `pr.sh` base re-pointing, rebase agent no longer builds the retarget). README rebase sentence stays true; unchanged.
- `tests/acceptance/test_pr.py`: new `BaseTest` (6 tests).

## Tests
- `test_pr.py`: 23 pass. `test_rebase.py`: 24 pass, untouched. `commands.unit`: 113 run, 36 skipped (discord.py absent), OK.
- Invariants encoded: one PATCH with `-f base=<branch>` only when the base differs; failed read sends no PATCH; usage errors make no gh call; a branch with shell characters reaches gh as one arg.
- No pre-existing test edited. No acceptance spec file added beyond `test_pr.py` (run alone with `python3 -m unittest discover -s tests/acceptance -p test_pr.py`: OK).
- Note: `python3 -m unittest tests/acceptance/test_pr.py` fails on import (`test_merge_message` not on path); the discover form is the single-file invocation.

## Doc claims
- `scripts/pr.sh` header `base:` paragraph: true per the `base` branch of the script (`pr view --json baseRefName`, unchanged/no PATCH, `-f base=`, `failed:` exit 1).
- `agents/rebase.md` Bookkeeping 1: "It reads the PR's base, sends no update when it already equals `<parent>`, and sends the branch name as a string" per the same code.
- `docs/guide.md` PR row additions per the above and the manage.md reconcile caller.

## Pinned outputs
None.

## Bug regression
Regression: `BaseTest` in `tests/acceptance/test_pr.py`, run in a scratch of `origin/main` (a15e37b): `python3 -m unittest discover -s tests/acceptance -p test_pr.py -k BaseTest`. 5 of 6 fail on the assertion that names the bug, e.g. `test_retargets_a_pr_whose_base_is_the_merged_branch`: `(2, '') != (0, 'base #57 set to main')` (no `base` subcommand: usage exit 2). The sixth (`test_usage_errors_make_no_gh_call`) passes at base because the unknown subcommand is also a usage error; the other five carry the regression.

Prose Bug part, base prose (a15e37b, `commands/manage.md`):
- 0.2: "Merged -> `integrated` and remove its `openPRs` entry (`headSha`, `rerunTally`) from `checkpoint.json`, then apply the ticket's `On merge` items" with no Rebases call, and the read lacked `baseRefName`.
- Rebases callers: tech-lead update push, babysitter FIXED, "Auto-merge exit 0 (`merged #<n> at <pin>`)", base-behind, and "any other"; no reconcile caller. Agent Bookkeeping 1 built `gh api ... -f base=<parent>` inline.
Changed prose: 0.2 "A row that turns `integrated` in this pass, including one merged by hand on GitHub, whose PR has open PRs above it: run Rebases, the reconcile caller. A row already `integrated` before the pass gets no call"; Rebases bullet "reconcile (`run` step 0.2 ...)" with cases (no open PR: no call; `baseRefName` not `baseBranch`: Needs you, no `pr.sh base`/`rebase.sh`; `headSha` absent: launch `code-factory:rebase` for the whole stack; otherwise retarget step then `rebase.sh --merged`, a `direct` babysitting caller); a "Retarget step" paragraph calling `pr.sh base` for the lowest child. Walk-through: bottom PR of three merged by hand, based on `baseBranch` -> row `integrated`, middle PR re-pointed, `rebase.sh --merged` over middle and top, `direct` start (base prose: none of these). Middle PR merged into the bottom's branch -> Needs you, no call (base prose: no handling).

## Mutation checks
Ran in scratch `mutate-ENG-184` (branch tip at 8447d1f; the only later change was deleting one redundant assertion, below). `tree-record.sh` before and after: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (the task checkout's hash is unchanged after the amend). No provisioning needed (no dependencies, no codegen). Lines are `tests/acceptance/test_pr.py`.

| item | break (scripts/pr.sh, `base` branch) | failed assertion |
|---|---|---|
| :268/:270 retarget test, set-to line | message `set $base` | :270 |
| :271 view call args | drop `--jq .baseRefName` from the gh pr view call | :271 |
| :273 single PATCH, `-f` string field | `-F` instead of `-f`; wrong base value | :273 |
| :276/:278 unchanged print | always PATCH, `if false` for the compare (base behavior: no compare) | :278 |
| :279 no PATCH when unchanged | PATCH then print unchanged | :279 |
| :281/:283 read failure line | `if cur=$(...)` (failure ignored); wording change | :283 |
| :284 no PATCH on failed read | PATCH before exit 1 | :284 |
| :286/:288 failed PATCH | `exit 0` on failed PATCH | :288 |
| :289 | deleted: no break could fail it separately (a double PATCH passed) and :288 already implies a PATCH was sent | n/a |
| :291/:303-304 rows (non-numeric, zero pr) | pr check dropped | :304 |
| :304 row `-main` | dash check and check-ref-format both removed (check-ref-format alone also rejects `-main`; the explicit guard is redundant by design) | :304 (4 subtests) |
| :304 rows `a..b`, empty branch, argument count | check-ref-format dropped; `(($# >= 3))` | :304 |
| :305 no gh call on usage error | gh call before the checks | :305 |
| :307/:310 one-argument branch | `eval gh api ...` | :310 |
| :311 branch value reaches gh intact | `base=${base%%[!a-z/]*}` truncation | :311 |
| rejected alternative: unquoted `$base` | equivalent for every name git accepts (no whitespace or glob characters), so no test can fail it; reported, not asserted | n/a |

## Clean
- codegen/build: none set. lint (`bash -n`, `py_compile`, shellcheck): ok. `git status` clean; diff stat shows only the six listed files.

## Invariant check
- Rules agree across agents: grepped `Auto-merge` / `Rebases` / `integrated` in manage.md, docs/guide.md, agents/rebase.md and updated each statement of the callers; "No Rebases step follows" (open-PR pass step 4) stays true for standalone and docs PRs.
- Merging stays gated: no `gh pr merge/ready/create` added; `pr.sh base` only PATCHes a base.
- Plugin paths stay portable: `${CLAUDE_PLUGIN_ROOT}` used.

## Unverified assumptions added
None beyond the ticket's list (the fake `gh` stands in for `pr view --json baseRefName --jq` and `api -X PATCH -f base=`).

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 2983fdf42cfd7b46a27001cd86313ef8b6ee1560
