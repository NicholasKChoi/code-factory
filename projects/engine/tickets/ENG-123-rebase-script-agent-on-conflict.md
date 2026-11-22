# ENG-123: Rebase open PRs with a script and launch the rebase agent only on a conflict

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**` matches the new `scripts/rebase.sh`; it force-pushes PR branches only and adds no PR open, un-draft, or merge step); Rules agree across agents (`commands/manage.md`, `agents/rebase.md`, `agents/tech-lead.md`, `commands/init.md`, `commands/upgrade.md` state what the rebase step does, who force-pushes, and which allow rules exist; they must read the same); Plugin paths stay portable (`commands/manage.md`, `agents/rebase.md`, `commands/init.md`, `commands/upgrade.md` name the new script only as `${CLAUDE_PLUGIN_ROOT}/scripts/rebase.sh`)
- **Unverified assumptions**: `gh pr list --search "is:open is:pr author:<prAuthor>" --json number,headRefName,baseRefName --limit 100` returns every open PR of the stack with its head and base branch names (the tests fake `gh` with a stub); after a squash merge that does not delete the head branch (`scripts/merge.sh` passes no `--delete-branch`), GitHub leaves the next PR's base naming the merged branch, and when the repo auto-deletes head branches it re-points that base to the merged PR's base branch (the script accepts both; the tests stub each); the force push and its lease are exercised for real against the fixture's bare origin; `gh pr list --repo <host>/<owner>/<repo>` accepts the host-qualified repo form, as `scripts/merge.sh` already relies on (the stub ignores `--repo`)
- **LOC estimate**: 250 (`scripts/rebase.sh` about 200 for REPO.md reads, the PR base and fork-point checks, the per-child replay, verify, push, and exit codes; `scripts/allow.sh` rule about 3; `commands/manage.md` Rebases rewrite about 30; prose in `agents/rebase.md`, `agents/tech-lead.md`, `commands/init.md`, `commands/upgrade.md`, `docs/guide.md`, `README.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #174; discovery standalone 2026-11-21

## Context

When a branch under an open stack moves, `commands/manage.md` Rebases launches `code-factory:rebase` every time, but the work is mechanical (find each child's own commits, `git rebase --onto`, verify, `push.sh --force-with-lease`) and 22 rebase reports so far held 0 real conflicts, so each launch is paid model time for a fixed command sequence. The agent is needed only for a conflict it must resolve to match the parent's own resolution, and for PR base and stack-footer repair when the stack's shape changed (a rung merged or was re-pointed). This is a Chore: the branches end up rebased and pushed as before; only who runs the steps changes, and the force-push order (bases checked before any push, parents before children, verify before push, stop at the first failure) is what keeps a stack from being half-rewritten.

## Scope

- `scripts/rebase.sh` (new file), with a header that states its contract: usage, every input, every printed line, and every exit code (house style: `scripts/push.sh`, `scripts/pr.sh`, `scripts/discovery.sh`). (respec 1)
  - **Inputs**: the project dir; the parent branch the lowest child must now sit on (the moved branch, or `baseBranch` when the moved branch's PR merged); the parent's old tip (the commit the lowest child was built on); on the Auto-merge path, the merged branch; then the open-PR child branches above it, bottom-up. The new parent tip is `origin/<parent branch>` as the script's own fetch sees it.
  - **Repo values**: `host`, `repo`, `prAuthor`, and `baseBranch` come from `REPO.md` in the factory dir, found from the project dir the way `scripts/checkout.sh` finds it (`realpath <project dir>/../..`). A missing `REPO.md` or an empty `host`, `repo`, or `prAuthor` is a usage error before any checkout or `gh` call.
  - **Order**: (1) make its scratch checkout with the checkout script (`scratch`, named after the parent branch as the agent's `rebase-<bottom branch>` is, from `origin/<parent branch>`), which fetches; (2) run the agent's PR query, `gh pr list --repo <host>/<repo> --search "is:open is:pr author:<prAuthor>" --json number,headRefName,baseRefName --limit 100`, after the checkout exists and before any rebase or push; (3) check the whole stack (below) before pushing anything; (4) per child, bottom-up: replay, verify, push; (5) remove the scratch checkout on every exit, after a `git rebase --abort` when a rebase stopped.
  - **Stack check** (before any push; a failure is the base-mismatch exit and pushes nothing): every child has exactly one open PR whose head is that branch (a child with no open PR is a mismatch); each child's PR base is the child below it; the lowest child's PR base is the parent branch, or, on the Auto-merge path, the parent branch or the merged branch (GitHub leaves it naming the merged branch unless the repo auto-deletes head branches); each child's old parent tip (the given old tip for the lowest child, the fetched `origin/<child below>` for the rest) is an ancestor of `origin/<child>`; and each child has at least one own commit above that old tip (a child with none is a mismatch, not an empty push).
    - (respec 2) **Old tip is the fork point** (off the Auto-merge path, that is, when no merged branch is given): the given old tip must equal the merge base of the new parent tip and `origin/<lowest child>`. Both callers there move the parent by a plain push (tech-lead never force-pushes; the babysitter pushes with `push.sh` and no force), so the correct old tip is always that merge base. Any other old tip is a mismatch: one not an ancestor of the new parent tip (unrelated, or a rewritten parent), one that is an ancestor of the lowest child but below its real fork point (a recorded head that missed an earlier parent move, which would make the parent's commits count as the child's own and pass verify), and one equal to the new parent tip (the manager recorded the new head before reading the old one). On the Auto-merge path the old tip is `merge.sh`'s pin, the exact head GitHub merged, and the ancestor rule above is the check (a squash merge leaves no merge base to compare).
    - (respec 2) **No unlisted PR above the stack**: no open PR other than the next listed child has its base equal to a listed child below the top, and no open PR has its base equal to the top listed child; a hit (a branching stack, or a PR opened after the manager built its list) is a mismatch, so no PR is left on old commits behind an exit 0. Open PRs whose base is the parent branch or, on the Auto-merge path, the merged branch (siblings of the lowest child, which includes every PR on `baseBranch`) are outside this check.
  - **Replay**: a child's own commits are the commits of `origin/<child>` above its old parent tip; replay them with `git rebase --onto <new parent tip> <old parent tip>` on a detached HEAD. The replay base is that old tip, not the first `+` line of `git cherry`: after a squash merge the merged parent's commits are not patch-identical to the squash commit, so a cherry-derived base would replay them onto the base branch. An own commit that `git rebase` drops because a patch-identical commit is already on the new parent (a rework copied onto the lower branch) is dropped, not duplicated.
  - **Verify** (before that child's push): the new parent tip is an ancestor of HEAD, and the commits above it are the child's own commits, in order, less only the ones the rebase dropped as already applied; any other lost or extra commit fails verify.
  - **Push**: `scripts/push.sh` with `--force-with-lease=<child>` to `refs/heads/<child>`; the lease is the `origin/<child>` the scratch checkout fetched in step 1, so a child that moved on origin after that fetch is rejected, not overwritten. The pushed tip is the new parent tip for the next child, and the child's pre-push `origin/<child>` is the next child's old parent tip.
  - **Output**: one line per pushed branch with its new tip, printed right after its push, on every exit (the manager records each as `openPRs.<PR>.headSha`); on a non-success exit, a line that names the outcome, the branch it stopped at, the cause (git's or the push's first error line), and every branch above it left unprocessed.
  - **Exit codes**: 0 means every child was rebased, verified, and pushed. Three other distinct non-zero codes, each documented in the header: a rebase conflict (the script runs `git rebase --abort`; children below it were pushed and printed; it and the children above it are not pushed); a base mismatch (the stack check failed; nothing was pushed); any other failure (the checkout call, the fetch, `gh`, verify, or a push rejected for any reason, lease included; nothing for that child or above it is pushed). A usage error uses the house usage code (2, as `scripts/push.sh` and `scripts/pr.sh` do), distinct from the three. The script never resolves a conflict, edits a PR, re-points a base, or merges.
- `scripts/allow.sh`: add the `rebase.sh` rule under `--with-prs` (not the always group), because the script force-pushes and so is as broad as `push.sh`; update the header's flag text. `commands/init.md` Permissions (the `--with-prs` bullet) and `commands/upgrade.md` Permissions check (the lookup list, the flag rule that says `--with-prs` when `push.sh` or `pr.sh` is missing, and the "what each missing rule costs" text) gain the `rebase.sh` rule. Where the manager's denied-call handling already names `push.sh` denied under `--with-prs` (`commands/manage.md` Auto-merge, the permission paragraph at the end of that section), a denied `rebase.sh` is handled the same way.
- `commands/manage.md` Rebases: the manager runs the new `scripts/rebase.sh` first, records each printed tip, and cites the script's exit codes as the header numbers them. (respec 1) Per caller, it passes:
  - a tech-lead update push (Batch gate step 4, both the no-blockers path and the non-fast-forward path): parent branch = the pushed branch, old tip = that PR's `openPRs.<PR>.headSha` as it stood before this push recorded the new head (so the manager reads it before overwriting it);
  - a babysitter FIXED on a PR with open PRs above it: parent branch = that PR's branch, old tip = the head recorded before the FIXED SHA is written;
  - Auto-merge exit 0 (`merged #<n> at <pin>`): parent branch = `baseBranch`, old tip = `<pin>` (the merged head), the merged branch named, children = the open PRs above it.
  - (respec 2) The manager does not call the script, and launches `code-factory:rebase` for the whole stack as before, when the old tip it would pass is unknown (`openPRs.<PR>.headSha` absent for the moved PR on the update-push or babysitter path; Recorded PR head says absent means unknown). It does not call the script when there are no children (an Auto-merge of a PR with nothing open above it). Any agent launch on this path comes only after the script has returned, so the script's scratch checkout is gone before the agent makes its own.
  - On exit 0 the manager launches no agent, except on the Auto-merge path, where the stack lost a rung: it then launches `code-factory:rebase` for Bookkeeping only (re-point the lowest PR's base when it still names the merged branch, and recompute stack footers), with the printed tips as the stack's current heads. On the conflict exit it launches the agent for the branch the script stopped at and the unprocessed branches above it; on the base-mismatch exit, for the whole stack; on the other-failure exit it launches no agent and puts the script's output under Needs you. Record the printed tips on every exit before any launch.
  - Fix every place in the file that says a rebase-agent launch happens or that the agent rewrote a branch (examples: the Recorded PR head paragraph "after each rebase-agent rewrite", the Batch gate lines that say "rebase them (Rebases)", Auto-merge's "rebase the next PR up (Rebases)" and its pin sentence, the agent table row for `rebase`) so each still reads true; the agent table row stays for the conflict, mismatch, and bookkeeping launches. This edits Rebases and cross-references, not the Subagents launch-rule paragraph that ENG-122 edits, so there is no dependency.
- `agents/rebase.md`: its description line, Inputs, and Cascade describe a launch after the new `scripts/rebase.sh` stopped (conflict or base mismatch) or a Bookkeeping-only launch after an Auto-merge; it takes the script's output as input, continues from the unprocessed branches, keeps the conflict-resolution rule and the Bookkeeping section, and uses the same replay base rule as the script (the parent's old tip) where it still replays by hand. Its step list stays only as far as the agent still performs it. (respec 1)
- `agents/tech-lead.md`: the push step's statement that the rebase agent is the only agent that force-pushes becomes untrue (the script force-pushes too), and the later sentence that a rebase cascade moves `origin/<branch>` must not name only the agent; fix both so they name the rebase step (the script or the agent). (respec 1)
- `docs/guide.md` (the `PR` flow row that lists `agents/rebase.md` and its scripts, and the agents table row for rebase) and `README.md` (the line that says rebase keeps PR stacks current): fix statements that the agent does every rebase; add `rebase.sh` to the script list in the guide.
- Tests: `tests/acceptance/test_rebase.py` (new file) on `tests/acceptance/fixture.py` and the `ScratchCase` style of `tests/acceptance/test_lock.py` (code repo, bare origin, `gh` stub on PATH as `tests/acceptance/test_merge.py` does), running the script as a subprocess. Cases are the Acceptance criteria below.
- `CHANGELOG.md` `## Unreleased`: one entry.
- Search the existing tests for what the change alters (example: `tests/acceptance/test_allow_coverage.py`, which pins the rules each `allow.sh` flag adds and scans every `${CLAUDE_PLUGIN_ROOT}/scripts/` call in the prompt files): a test of the rule lists gets the new rule the way it already treats `push.sh` under `--with-prs`; any other test keeps its assertions.

**Out of scope:** the stack-footer and base-branch repair itself (stays with the agent); rebasing sibling PRs of the lowest child (open PRs on the parent branch or the merged branch that the manager did not list); (respec 2) resolving conflicts in the script; changing when Rebases is triggered; making `scripts/merge.sh` delete head branches; a migration (no `REPO.md` field or state format changes); the behavior of the scratch-checkout and push scripts the new script calls.

## Diagrams

```mermaid
flowchart LR
  M[manager Rebases] -->|"parent branch, old tip, merged branch, children"| S[rebase.sh]
  R[(REPO.md)] -->|"host, repo, prAuthor, baseBranch"| S
  S -->|"scratch checkout, fetch, rebase --onto"| C[scratch checkout]
  S -->|"gh pr list: PR heads and bases"| G[GitHub]
  S -->|"force-with-lease push of each child"| O[origin]
  S -->|"printed tips + exit code"| M
  M -->|"conflict or mismatch exit; Bookkeeping after a merge"| A[rebase agent]
```

```mermaid
flowchart TD
  subgraph read
    A1[read REPO.md] --> A2[scratch checkout + fetch] --> A3[gh pr list] --> A4{stack check}
  end
  subgraph act["act, per child bottom-up"]
    B1[rebase --onto new tip, old tip] --> B2{conflict?}
    B2 -- no --> B3{verify}
    B3 -- ok --> B4[push with lease]
  end
  subgraph record
    D1[print tip] --> D2[next child]
  end
  A4 -- mismatch --> X2[exit mismatch, nothing pushed]
  A4 -- ok --> B1
  B2 -- yes --> X1[abort, exit conflict]
  B3 -- fail --> X3[exit other]
  B4 -- rejected --> X3
  B4 -- ok --> D1
  D2 --> B1
  X1 & X2 & X3 & D2 --> Z[remove scratch checkout]
```

## Acceptance criteria

- [ ] A stack with no conflict is rebased by the script: every child's branch on origin ends with the new parent tip as an ancestor and exactly its own commits above it, the printed tips equal the pushed tips, and the exit status is 0; a test fails if a child is replayed onto the old parent tip or carries extra or missing commits. (respec 1)
- [ ] (respec 1) On the Auto-merge path, with a parent of two or more commits squash-merged into the base branch, the lowest child ends on the base branch tip with only its own commits above it; a test fails if the merged parent's original commits are replayed (as a replay base taken from `git cherry` would do). A lowest PR whose base names the merged branch and one whose base names the base branch are both accepted there; a test fails if either gets the base-mismatch exit.
- [ ] (respec 1) A child with an own commit patch-identical to one already on the new parent ends with that commit once (on the parent), not twice, and the script exits 0; a test fails if the commit is duplicated or if verify rejects the drop.
- [ ] A child that conflicts is aborted and left unpushed on origin, the children below it are pushed and printed, the output names the conflicting branch and the unprocessed branches above it, and the exit status is the conflict code; a test fails if the conflicting child, or a child above it, is pushed.
- [ ] (respec 2) The base-mismatch exit fires before any push, with no branch moved on origin, for each of: a child's PR base that is not the branch below it; a listed child with no open PR; a child whose old parent tip is not its ancestor; a child with no own commits above its old parent tip; an unlisted open PR whose base is a listed child below the top other than the next listed child, and one whose base is the top listed child. An open sibling PR on the parent branch does not cause it. A test fails if any branch moved on origin on that exit or if any of these cases exits otherwise.
- [ ] (respec 2) Off the Auto-merge path, `tests/acceptance/test_rebase.py` covers the old-tip hotspot: an old tip that is an ancestor of the lowest child but below its real fork point (the parent had moved before the recorded head, so the parent's later commits sit under the child), an old tip that is not an ancestor of the new parent tip, and an old tip equal to the new parent tip each get the base-mismatch exit with nothing moved on origin; a test fails if the stale-but-ancestor case replays the parent's commits as the child's own or exits 0.
- [ ] (respec 1) A verify failure on a child (the test forces it) pushes nothing for that child or any above it, keeps the children below it pushed and printed, and exits with the other-failure code naming the cause; a test fails if that child or one above it moves on origin.
- [ ] (respec 1) A push rejected for a reason other than the lease (the test makes origin refuse it) stops the cascade with the other-failure code and names the branches left unprocessed; a test fails if any child above it moves on origin.
- [ ] (respec 1) A push whose lease no longer matches origin (the `gh` stub moves the child on origin during the PR query, after the script's fetch) is rejected rather than overwriting, with the other-failure code; a test fails if the child's moved commit is gone from origin.
- [ ] (respec 1) The scratch checkout is removed, and not left mid-rebase, on every exit: success, conflict, base mismatch, and each other-failure case above; one table-driven test covers every exit and fails if the checkout path remains after any of them.
- [ ] (respec 1) The three non-success outcomes exit with three distinct non-zero codes the header documents, distinct from the usage code; a missing `REPO.md` or an empty `host`, `repo`, or `prAuthor` is a usage error with no `gh` call and no checkout made; `commands/manage.md` Rebases cites the same codes the header gives (checked by reading).
- [ ] `scripts/allow.sh --with-prs` adds the `rebase.sh` rule and plain `scripts/allow.sh` does not; a test fails if the rule lands in the always group.
- [ ] (respec 2) `commands/manage.md` Rebases runs the script with the inputs each caller (update push, babysitter FIXED, Auto-merge) supplies, skips it for a whole-stack agent launch when the recorded old head is absent and skips it entirely when there are no children, and launches the rebase agent only on the conflict and base-mismatch exits, for an unknown old head, and for Bookkeeping after an Auto-merge, always after the script returned; no statement in `commands/`, `agents/`, `pipelines/`, `docs/`, or `README.md` says the agent runs on every rebase or is the only one that force-pushes (checked by reading, since wording is not tested).
- [ ] Pre-existing tests keep their assertions except a test of the `allow.sh` rule lists, which gains the new rule; `commands.lint` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: risk (order-dependent force pushes make it `high`); the inputs and expected PR base per caller, which left the Auto-merge path (a squash-merged parent) to hit a base mismatch or replay the merged commits; where `host`, `repo`, `prAuthor` come from; a branch with no open PR or no own commits; where the `gh` call sits relative to the fetch; the success code; `agents/tech-lead.md`'s "only the rebase agent force-pushes".
- Changed: Risk `high`; the replay base is the parent's old tip (supplied by the manager per caller) instead of `git cherry`; the Auto-merge path accepts a lowest base naming the merged branch or the base branch and launches the agent for Bookkeeping only; REPO.md lookup, stack-check rules, exit 0 for success, and criteria for verify failure, non-lease push rejection, cherry-equivalent drops, squash merge, and scratch removal on every exit; `agents/tech-lead.md` added to Scope.
- No branch work exists yet; nothing to keep.

## Re-spec 2 - 2026-11-21

- Underspecified: nothing checked the manager-supplied old tip, so a stale recorded head below the child's fork point replayed the parent's commits as the child's and passed verify; what the manager does when `headSha` is absent or there are no children; an unlisted open PR above a listed child was left on old commits behind an exit 0.
- Changed: off the Auto-merge path the old tip must equal the merge base of the new parent tip and the lowest child (else base mismatch); the stack check rejects an unlisted PR based on a listed child (siblings of the lowest child excluded, now out of scope); the manager skips the script for a whole-stack agent launch when the old head is unknown, skips it with no children, and launches any agent only after the script returns; new hotspot criterion on `tests/acceptance/test_rebase.py` and new mismatch rows.
- No branch work exists yet; nothing to keep.

## Rework 1 - 2026-11-21 (review, text)

Findings (reports/ENG-123-review-8.md), each a text fix:

### Required fixes
- [x] (text) `agents/rebase.md:52-53`: replace "On a base mismatch whose cause is the old tip, take the commit below the PR's own commits (`gh pr view <n> --json commits`) instead." with "On a base mismatch whose cause is the old tip, and on a whole-stack launch (no old tip given), take as the lowest child's old parent tip the commit below its PR's own commits (`gh pr view <n> --json commits`) instead."
- [x] (text) `scripts/rebase.sh:46-48`: replace those header lines with:
  #   <outcome> <child>: <cause>; unprocessed above: <child>... | none
  #                                   on exit 1, 3, or 4 (not when a signal ends the run), after the
  #                                   pushed lines and before any cleanup line; <child> is where it
  #                                   stopped and <outcome> is `failed`, `conflict`, or `base-mismatch`
- [x] (text) `agents/rebase.md:17`: replace "and its last line," with "and its outcome line (a `cleanup:` line may follow it),".
- [x] (text) `commands/manage.md:1454`: replace "(it pushes each child, each push bounded at 30 s)" with "(it pushes each child through `push.sh`, whose timeout is 30 s per attempt)".
