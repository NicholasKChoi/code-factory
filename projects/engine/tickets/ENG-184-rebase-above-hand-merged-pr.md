# ENG-184: Rebase and retarget the open PRs above a PR merged outside the manager

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: `gh pr view <n> --json baseRefName --jq .baseRefName` prints the PR's current base branch; `gh api -X PATCH repos/<repo>/pulls/<n> -f base=<branch>` re-points an open PR's base and the PR keeps its head; the batched `gh pr list --json` accepts `baseRefName` and `headRefName` next to the fields reconcile already reads; with `delete_branch_on_merge` on, GitHub re-points an open child of a merged-and-deleted branch to the base by itself, but only after the merge, and a child of a squash merge still carries the parent's original commits until rebased
- **LOC estimate**: 90 (scripts/pr.sh `base` subcommand ~45 with header; commands/manage.md Rebases and run step 0.2 prose ~35; agents/rebase.md Bookkeeping 1 ~5; rebase.sh header ~5)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "(standalone bug) Priority: high. A stacked PR merged by hand on GitHub leaves the PRs above it unrebased" (owner via session, 2026-11-28; live test with throwaway PRs #246-#248)

## Context

A PR merged by hand on GitHub (not by Auto-merge) leaves the open PRs above it untouched: the PR above it still targets the merged branch, and merging it lands its change in a dead branch while GitHub shows "Merged". Cause: `commands/manage.md` Rebases has no caller for a merge that `run` step 0.2 (Merges) discovers, since 0.2 only turns the row `integrated`, and step 0.5 (Behind PRs) selects `milestone=none` rows only; and the base retarget exists only as `agents/rebase.md` Bookkeeping 1 (a `gh api` call the agent makes), because `scripts/rebase.sh` never re-points a base, so an Auto-merge child keeps the merged branch as its base until the agent runs. The rebase script's tests (`tests/acceptance/test_rebase.py`) cover a squash-merged parent through `--merged`, but nothing drives that path from a merge the manager did not make, and no test covers a base re-point because none was scripted.

Docs: `docs/guide.md` (the `PR` row naming Rebases and `rebase.md`, and the `rebase` agent row), `commands/manage.md` Rebases and `run` step 0.2

## Scope

- `scripts/pr.sh`: new subcommand `pr.sh base <host/owner/repo> <pr> <base>`, so the base re-point is one tested script call instead of agent-built `gh` text. It reads the PR's current base with `gh pr view <pr> --json baseRefName`; when it already equals `<base>` it prints `base #<pr> unchanged` and sends no PATCH; otherwise it PATCHes the base as a raw string field (`-f`, as the existing `body` and `footer` calls shape their `gh api` PATCH, same `--hostname`) and prints `base #<pr> set to <base>`. A failed read or PATCH prints one line `failed: <why>` and exits 1, and a failed read sends no PATCH. A usage error (argument count, a non-numeric pr, a branch name `git check-ref-format --branch` rejects or one starting with `-`) exits 2 with a stderr message and no `gh` call. Update the header (usage, the subcommand, stdout lines, exit codes) and the `usage()` text. `pr.sh` is already in the `--with-prs` allow group, so no `allow.sh` change is needed.
- `agents/rebase.md` Bookkeeping 1: the base fix calls `pr.sh base` instead of the inline `gh api` command; the Report back table still says the PR base.
- `commands/manage.md` Rebases, new callers and step:
  - Reconcile caller (a merge `run` step 0.2 discovers, including one made by hand on GitHub): after the row turns `integrated` in that pass, when the merged PR's base was `baseBranch` and open PRs sit above it, run the `--merged` form of `rebase.sh` with `<parent>` = `baseBranch`, `--merged` = the merged PR's branch, and `<old tip>` = that PR's `openPRs.<PR>.headSha` as it stood before 0.2 removed its entry. Children are the open PRs bottom-up: the PR based on the merged branch or (GitHub having re-pointed it) on `baseBranch` whose graph row depends on the merged row, then each PR based on the one below. Cases the prose must state: no open PR above, so no call; `headSha` absent, so launch `code-factory:rebase` for the whole stack as the other callers do; a merged PR whose base was not `baseBranch` (a non-bottom PR of a stack, merged into the branch of the PR below it), so the stack goes under Needs you with no retarget and no `rebase.sh` call. The 0.2 read gains the fields it needs for this (the base branch name). The exits are handled as the Auto-merge caller's are (exit 0 launches the rebase agent for Bookkeeping only; 3 and 4 launch it; 1 and 2 go under Needs you); its babysitting step is the `direct` call, since the children's pushed heads need a wait that nothing else starts. Auto-merge's own reconcile of a PR it merged keeps its existing Rebases call and is not repeated by this caller: 0.2 acts only on a row that turns `integrated` in the pass, and Auto-merge turns it first.
  - Retarget step, before the `rebase.sh` call on the Auto-merge and reconcile callers (both pass `--merged`): `pr.sh base <host>/<repo> <lowest child PR> <baseBranch>` for the lowest child, log an `issue:` on a failed call, and go on (the rebase does not depend on it). `--merged` accepts either base for the lowest child, so a child GitHub already re-pointed is `unchanged`.
  - Update the Rebases statements that name the callers (the list in the callers bullets, the babysitting step's `direct` description, the Auto-merge exit 0 bullet) so each says the retarget is a script call and the reconcile caller exists. Statements elsewhere in `commands/manage.md` that say Rebases follows only a push, a babysitter FIXED, an Auto-merge, or base-behind (search `Rebases` and `integrated`; for example the open-PR pass step 4 "No Rebases step follows", which stays true for standalone and docs PRs) are checked and fixed where the new caller makes them untrue.
- `scripts/rebase.sh` header: `--merged` is described as the Auto-merge path only; it also serves a reconcile of a merge made outside the manager. No behavior change.
- `docs/guide.md`: the `PR` row says Rebases serves a stack, a standalone PR that fell behind, and an Auto-merge; add the merge reconcile, list `pr.sh` base re-pointing next to `footer`, and say the rebase agent no longer builds the retarget itself; the `rebase` agent row (line naming "repairs PR bases") keeps its claim. Search `README.md` too (its rebase sentence stays true).
- Existing tests: `tests/acceptance/test_pr.py` cases that pin `pr.sh`'s usage text or subcommand list gain the new subcommand; `tests/acceptance/test_rebase.py` keeps its assertions (no `rebase.sh` behavior changes). The implementer lists every test it edits.
- Not changed, though they describe `pr.sh` and `rebase.sh` by purpose (`scripts/allow.sh`, `commands/init.md` Permissions, `commands/upgrade.md`): their wording stays true for a non-exhaustive list, and another ticket is editing those files in parallel.

**Out of scope:** changing `rebase.sh` stack-check or replay behavior; a PR merged into a branch other than `baseBranch`; recovering a stack whose merge was reconciled in an interrupted pass before this change; auto-merging the rebased children from the reconcile; the base-behind caller and its `milestone=none` selection.

## Diagrams

```mermaid
flowchart TD
  GH[GitHub: PR merged by hand] -->|merged, base tip moved| R[run 0.2 Merges: row integrated]
  R -->|merged branch, headSha, baseRefName| M[manage.md Rebases: reconcile caller]
  M -->|retarget lowest child| P[pr.sh base]
  P -->|PATCH base=baseBranch| GH
  M -->|baseBranch, old tip, --merged| S[rebase.sh]
  S -->|force-push children| GH
  S -->|exit 0: bookkeeping; 3/4: cascade| A[rebase agent]
  A -->|footer, base via pr.sh| GH
  M -->|direct, pushed heads| B[babysit-start.sh]
```

## Acceptance criteria

- [ ] A regression test in `tests/acceptance/test_pr.py` (fails at the base, where `pr.sh` has no `base` subcommand): given a PR whose current base is the merged branch, `pr.sh base` sends exactly one PATCH carrying the new base as a string field and prints the `set to` line; the fake `gh` records the call.
- [ ] A test covers a PR whose base already equals the target: no PATCH is sent, `unchanged` is printed, exit 0.
- [ ] Tests cover a failed read (no PATCH, one `failed:` line, exit 1) and a failed PATCH (`failed:` line, exit 1), and usage errors (a non-numeric pr, a branch name starting with `-`, a wrong argument count) exit 2 with no `gh` call.
- [ ] A branch name containing characters special to a shell or to `gh` flag parsing reaches `gh` as one argument; a test fails if it is split or taken as an option.
- [ ] `agents/rebase.md` Bookkeeping 1 and `commands/manage.md` Rebases make the retarget through `pr.sh base`, with no inline `gh api ... base=` command left in either file's retarget step (review reads the text against the script header).
- [ ] (respec 1) `commands/manage.md` Rebases names the reconcile caller and states, as its own cases: a merge with no open PR above makes no call; an absent `headSha` launches the rebase agent for the whole stack; a merged PR whose base was not `baseBranch` (a middle or top PR of a stack merged into the PR below it) goes under Needs you with no `pr.sh base` or `rebase.sh` call; a row already `integrated` before the pass is not rebased again, so Auto-merge's own reconcile does not run it twice; the exits are routed as the Auto-merge caller's. For the input "the bottom PR of a three-PR stack, based on `baseBranch`, merged by hand; the middle PR still based on the merged branch" the corrected prose gives: row `integrated`, the middle PR re-pointed to `baseBranch`, `rebase.sh --merged` over the middle and top PRs bottom-up, babysitting `direct` start; the base prose gives none of these. For the input "the middle PR of a three-PR stack merged by hand into the bottom PR's branch" the corrected prose gives: the stack under Needs you and no retarget or `rebase.sh` call. The implementer's report quotes the base prose of Rebases and `run` step 0.2 (file and base SHA) and the changed prose; review treats a missing or non-discriminating record as a `test` finding. (review-checked: the callers are prompt prose; the script they call is tested above)
- [ ] The `docs/guide.md` `PR` row names the reconcile of a merge made outside the manager among Rebases' callers and `pr.sh`'s base re-pointing; no statement in `commands/manage.md` or `docs/guide.md` still says Auto-merge is the only merge that triggers a rebase of the PRs above it.
- [ ] Pre-existing `tests/acceptance/test_rebase.py` assertions are unchanged and pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-28

- Underspecified: the reconcile criterion's worked input merged the middle PR of a stack, which Scope sends to Needs you because its base is not `baseBranch`.
- Changed: the worked input is now the bottom PR of a three-PR stack (middle PR retargeted, middle and top rebased), plus a second input where a middle-PR merge goes under Needs you; Scope's non-`baseBranch` case now names that case and rules out the retarget too.
- Branch work: no branch exists yet; the rest of Scope stands.

## Rework 1 - 2026-11-28 (review)

### Findings

See reports/ENG-184-review-6.md: manage.md double-rebase wording (1033), babysitting list (252), test name (test_pr.py:306).

Bounced at tip 2983fdf; no other gate had passed it.

### Required fixes

- [ ] commands/manage.md:1033 - (text) Replace "A row that turns `integrated` in this pass, including one merged by hand on GitHub, whose PR has open PRs above it: run Rebases, the reconcile caller. A row already `integrated` before the pass gets no call, so Auto-merge's own reconcile of a PR it merged (which turns the row first) is not repeated here." with exactly:
  "A row that turns `integrated` in this pass, including one merged by hand on GitHub, whose PR has open PRs above it: run Rebases, the reconcile caller. A row already `integrated` before the pass gets no call. Auto-merge's reconcile of a PR it merged (Auto-merge exit 0) makes no reconcile call either, since its own Auto-merge caller rebases the PRs above."
- [ ] commands/manage.md:252 - (text) Replace "the push, FIXED, and directed ones end in its babysitting step" with exactly "the push, FIXED, reconciled-merge, and directed ones end in its babysitting step".
- [ ] tests/acceptance/test_pr.py:306 - Rename `test_a_branch_with_shell_and_flag_characters_is_one_argument` to `test_a_branch_with_shell_characters_is_one_argument`; body unchanged.
