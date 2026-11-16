# ENG-036: Make `checkout.sh task` replay local-only commits onto a moved origin branch

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 85 (scripts/checkout.sh `cmd_task`, `reconcile_existing`/`reconcile_and_fetch`, `decide_reconcile`, and `reconcile`, plus the usage header; prose in agents/tech-lead.md and commands/manage.md)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md "(standalone bug) `checkout.sh task` syncs a task branch to a moved origin only when origin moved before the rework commits landed" (found by tech-lead on ENG-011)

## Context

A task whose PR is open can get rework commits (implementer, local only) after `origin/<branch>` has moved:
the rebase agent force-pushes a rewritten upper branch once the lower PR merges, or the babysitter pushes a
FIXED commit. The local branch then has commits origin lacks and origin has commits the local branch lacks.

### Cause

`scripts/checkout.sh` `decide_reconcile` handles a moved origin in three ways: fast-forward when local is an
ancestor, reset when `git cherry` finds no local-only commits, and `die 4` ("diverged with N local-only
commit(s)") when it finds any. Rework commits are exactly local-only commits, so a move that lands after them
always hits exit 4. The next `checkout.sh task` call (implementer rework, acceptance-test) stops, and
tech-lead's plain `push.sh <branch>` (agents/tech-lead.md step 3) is rejected as non-fast-forward, a
human-stop, because nothing ever integrates the two sides. agents/tech-lead.md step 3 ("after a rebase
cascade or a babysitter fix a plain push still suffices, because `checkout.sh task` reconciles each task
branch onto a moved `origin/<branch>` before new commits land on it") is true only when the move comes before
the commits.

### Evidence

`tests/acceptance/test_checkout.py` pins the divergence as an error
(`test_diverged_with_local_only_commits_exits_4_untouched`, and
`test_cherry_is_consulted_so_a_rewritten_remote_with_new_patches_exits_4`); nothing covers a clean replay, so
no gate saw the stall. The ENG-011 tech-lead report names the case.

### Which commits a replay carries

A rebase onto `origin/<branch>` drops only commits that are patch-identical to a commit on origin. The
repo merges with `autoMerge.method: squash`, so after a lower PR merges and the rebase agent rewrites the
upper branch onto the squash commit, the upper task checkout still holds the lower branch's individual
commits; `git cherry` marks each `+` and a plain rebase replays them. Review 1 reproduced this with the
same `git rebase` the first implementation runs: a lower commit that a later main commit had partly
deleted was replayed and brought the deleted line back, with exit 0. The rebase agent avoids this by
replaying only the commits above the child's previous origin tip (agents/rebase.md Cascade steps 1-2,
the replay base). A task checkout's `origin/<branch>` before the call fetches is that previous tip, but
only when the checkout fetched it: tech-lead pushes from its scratch (agents/tech-lead.md step 3) and the
rebase agent and babysitter from theirs, so today a task checkout's `origin/<branch>` is absent or stale
after its first push until some later `checkout.sh task` call fetches.

### Ruled out

Letting tech-lead force-push: force-with-lease stays the rebase agent's alone (agents/tech-lead.md step 3).
Merging origin into the local branch: it leaves a merge commit in a stacked task branch the rebase agent
later rewrites. Replaying every `+` commit `git cherry` reports (the first implementation): it resurrects
code a squash-merged lower PR's later history deleted (above). Replaying everything above the previous
origin tip and trusting origin for the commits below it (`git rebase --onto origin/<b> <previous tip>`
with no further check): it would also handle the squash case, but it silently drops local commits whose
only copy on origin is a squash or a rewrite this checkout never saw verified; that hand-off is the
rebase agent's, so this ticket stops instead.

## Scope

- `scripts/checkout.sh` `decide_reconcile` and `reconcile`: when the branch and `origin/<branch>` have
  diverged and `git cherry` finds local-only (`+`) commits, replay them onto `origin/<branch>` (a rebase,
  so commits patch-identical to one on origin are dropped and the result is a descendant of origin)
  instead of `die 4`, but only when the replay guard below passes. (respec 4)
- The replay guard (respec 4, option (b) of review 1: the cherry rebase above plus an exit-4 guard). The
  **previous origin tip** is the value of `refs/remotes/origin/<branch>` in the checkout before this
  call's `fetch_origin` runs. `cmd_task`'s reuse path records it before fetching and hands it to the
  reconcile (through `reconcile_existing` and `reconcile_and_fetch`). A replay runs only when all hold:
  a previous origin tip exists; the branch descends from it; and every `+` commit is above it (not an
  ancestor of it, so it is in `<previous tip>..<branch>`). Otherwise exit 4 before anything moves (the
  branch, HEAD, index, tree, and the fetched origin refs as the call left them), with a message that
  names the branch and says its local-only commits are not all above the origin tip this checkout last
  fetched. Cases the guard stops: a squash-merged lower branch whose commits the upper checkout still
  holds (they sit below the previous tip); the new-clone path of `cmd_task` (no previous tip; a
  divergence there exits 4 as at the base); a checkout whose `origin/<branch>` was absent before the
  call; and a repeat call after any call that fetched the move and then stopped (the previous tip is now
  the moved origin, which the branch does not descend from). Why (b) and not (a): both stop the squash
  case only through the same guard; (b) keeps the first implementation's rebase and its abort path
  unchanged and adds one check in `decide_reconcile`, and the `git cherry` drop of patch-identical
  commits stays the only drop rule. The fast-forward, reset, and none paths are unchanged and take no
  guard. The guard's git reads (ancestry checks, the commit list) fail closed (LESSONS: destructive-step
  rule): a failed read exits non-zero with nothing moved, never reads as "guard passed". (respec 4)
- A replay that cannot finish cleanly (conflict, or any failed git step) is aborted and the branch,
  HEAD, and tree are exactly as before, then exit 4 with a message naming the branch and that the replay
  conflicted. The existing guards stay in front of the move: a dirty tracked tree and an untracked file
  the move would overwrite still exit 4 before anything moves, as for fast-forward and reset. Every
  command whose output or status decides the replay fails closed. `reconcile_existing` still prints
  `updated <path> <sha>` with the new tip when the tip moved.
- `decide_reconcile`'s comment names the globals it sets for `reconcile` (`action`, and the `+` count the
  first implementation made global), or the count goes back to a local passed on (review 1 note 3).
  (respec 4)
- The `checkout.sh` usage header: the `task` description ("fast-forward, or reset when `git cherry` finds no
  local-only commits") and the exit 4 line ("diverged with local-only commits") become untrue; fix both.
  The end state names the replay guard as an exit 4 cause and says a rebase drops only patch-identical
  commits (the first implementation's "commits origin already has are dropped" claims more). (respec 4)
- `agents/tech-lead.md` step 3: the sentence "After a rebase cascade or a babysitter fix a plain push
  still suffices, because `checkout.sh task` reconciles each task branch onto a moved `origin/<branch>`
  before new commits land on it" is the only place that claims a sync happens; nothing runs one today.
  Rewrite it to the end state: the manager syncs each open-PR task in Batch gate step 1, before simplify
  and suite, and checks again before launching tech-lead (below), so a plain push suffices for a branch
  that origin has not moved since that check. Keep the rule that a non-fast-forward rejection is a
  human-stop and never retried with force. (respec 2)
- `commands/manage.md` Batch gate. Owner decision (Q50 A): after a sync moves a tip, re-run tests
  only. No review and no acceptance-test is re-run; a replay that changed the task's own commits is a
  human-stop instead (the own-commit check below). At the base the Batch gate has no update-task sync in
  any step; this ticket adds it to step 1 and a re-check to step 4. (respec 3)
  - Step 1 (Batch), sync. Before step 1 decides new, update, or skipped, run
    `checkout.sh task "$PROJECT_DIR" <branch>` for every `tested` candidate whose row has an open PR,
    bottom-up through each stack. Before each call, record in the task checkout the pre-call record:
    the branch tip (the pre-sync tip) and the own-commit list (defined below) taken against the
    checkout's `origin/<branch>` as it stands before the call fetches. Step 1 then decides with the
    post-sync tips, so a task whose tip now equals its PR's recorded head (every local commit dropped as
    patch-identical to one on origin) is skipped by the existing skip rule, and a changed tip is recorded
    as the row's branch tip. The step's description of what the sync does says patch-identical where it
    says origin already has a commit (the first implementation's "a reset when origin already has every
    local commit" and "dropped as already on origin"), and names the replay guard's stop. (respec 4)
  - Step 1, a stopped sync. A non-zero exit (exit 4 on a conflicting or guarded replay, or any other) stops that task
    only, not the batch: it stays `tested`, leaves the batch, nothing is pushed for it, and the script's
    message goes under Needs you (on the board when `questionBoard` is true). Every candidate that
    depends on it, directly or through another candidate, is not synced and leaves the batch this pass,
    staying `tested`. State that step 2's "a non-zero `checkout.sh` exit stops the batch" covers
    simplify's `checkout.sh fetch` calls and not the step 1 sync. (respec 2)
  - Own-commit check, run right after each step 1 sync and before the next task's sync. A task's
    own-commit list is the ordered patch-ids (`git patch-id --stable`) of the commits in
    `origin/<branch>..<branch>` in its task checkout: the local commits the replay carries. The check
    compares the list from the pre-call record with the list taken after the call (against the fetched
    `origin/<branch>`). It reads only refs the task checkout holds before and after the call, so it never
    needs the pre-sync tip to be reachable. Skip the check when the post-sync tip equals the pre-sync tip
    or equals the PR's recorded head. Equal lists keep the task in the batch. Unequal lists (a commit
    changed, dropped, or added), or a failed command while taking either list, are a human-stop: the task
    stays `tested`, leaves the batch, nothing is pushed for it, and it goes under Needs you naming the
    branch and that the sync changed its own commits; its dependents leave the batch as for a stopped
    sync. (respec 3) The command that takes the list is one pipeline the shell rule accepts: a short `&&`
    chain (`set -o pipefail && ...`), not a `;` chain (common.md Shell commands; review 1 note 2).
    (respec 4)
  - Step 4 (Tech-lead), re-check before launching. Run `checkout.sh task "$PROJECT_DIR" <branch>` again
    for each update task, bottom-up, taking a fresh pre-call record (tip and own-commit list, as in step
    1) before each call. A move is an `updated` output line, or a printed tip that differs from the tip
    the suite ran on for that branch. When the only moved task is the top of the batch's stack and its
    own-commit check (against the step 4 pre-call record) passes, re-run the suite once on the new
    top-of-stack SHA (results route as step 3) and then launch tech-lead. These are human-stops (tasks
    stay `tested`, nothing pushed, the cause under Needs you): a moved task with batch members above it
    (they no longer sit on its tip); a moved task whose own-commit check fails; and a non-zero exit, which
    is reported with the script's message. The suite re-runs at most once per batch gate; the check is
    not repeated after that re-run, and a later move surfaces as tech-lead's non-fast-forward
    human-stop. (respec 3)
  - After tech-lead, record origin's tip in each pushed task's checkout. Where step 4 records each
    pushed head as its PR's `headSha` (the no-blockers path and the non-fast-forward path alike), run
    `checkout.sh task "$PROJECT_DIR" <branch>` for each pushed task, bottom-up, so its checkout's
    `origin/<branch>` is the pushed head and the replay guard has a previous origin tip the next time
    origin moves. Tech-lead pushes from its scratch, so until a later `checkout.sh` call fetches, the task checkout's
    `origin/<branch>` is a tip from before the push; with the pushed head there, the guard replays
    only commits made after the push. (rework 2) A
    non-zero exit or a printed tip other than the pushed head is noted under Needs you naming the
    branch; it changes no row state and pushes nothing. Base-only branches are not pushed and are not
    synced here. (respec 4)
  - No change to `agents/review.md` or the manage.md Checkouts table's review row: no step re-runs
    review after a sync. (respec 3)
  - State this rule the same way in `agents/tech-lead.md` (Rules agree across agents).
- Readers per CLAUDE.md and Rules-agree: grep `agents/`, `commands/`, `pipelines/`, `references/`,
  `docs/guide.md`, `README.md` for statements about `checkout.sh task` reconciling, exit 4 on divergence,
  and "plain push"; fix each the change makes untrue. Known statements (examples; the grep decides):
  `commands/manage.md` Checkouts, "Task checkouts are at `<branch>`: implementer and docs make them with
  `checkout.sh task`, and acceptance-test, simplify, and rework reuse them" (the manager's Batch gate now
  runs it too); the `agents/tech-lead.md` `description:` frontmatter, "updates that PR instead: plain
  push, body rewritten" (the plain push holds only after the manager's sync); and tech-lead.md step 3
  above. `references/common.md` Checkouts ("A `checkout.sh` exit 4 (the call would lose work)")
  stays true and is not edited. Scope names the statements, not their replacement text. (respec 2)
- Existing tests: a test of the changed behavior (the two divergence tests above, and any other that expects
  exit 4 for a clean divergence) gets the new expected outcome; tests of the guards (dirty tree, untracked
  file, failing git probes) keep their assertions. The implementer lists every test it edits.
- Tests on the branch (respec 4): a test of the conflict or abort path must reach the rebase, so the
  local commit that conflicts sits above the previous origin tip; a setup where the only `+` commit is at
  or below the previous tip (for example the branch's `rewrite_origin_with_a_clashing_patch`, which
  rewrites origin under an unchanged local tip) now exercises the guard instead and is rebuilt or
  re-pointed to assert the guard. Review 1 note 1 (`assert_replay_aborted` used by one of two tests that
  repeat its assertions) is folded in: both use it or neither does.
- `CHANGELOG.md` `## Unreleased` entry, which says a rebase drops patch-identical commits (not "commits
  origin already has") and names the replay guard. (respec 4)

**Out of scope:** changing who may push (tech-lead stays the only pusher, never force); a new
exit code or subcommand; `scratch`, `fetch`, `clean`, `convert`; stack-wide rebasing (the rebase agent's
job); a state migration (no REPO.md field, state file, or layout changes).

## Diagrams

Changes a state machine (the reconcile decision), so:

```mermaid
stateDiagram-v2
    [*] --> none: local == origin, or local ahead
    [*] --> ff: local is ancestor of origin
    [*] --> reset: diverged, cherry finds no local-only commits
    [*] --> guard: diverged, cherry finds local-only commits (was exit 4)
    guard --> exit4: no previous origin tip, branch not a descendant of it, or a + commit at or below it (respec 4)
    guard --> replay: every + commit above the previous origin tip
    replay --> done: rebase clean, tip is a descendant of origin
    replay --> exit4: dirty tree, overwriting untracked file, or conflict (aborted, branch untouched)
    ff --> done
    reset --> done
    none --> done
```

The previous origin tip is `refs/remotes/origin/<branch>` as the checkout held it before the call's
fetch; the guard runs after the fetch and before any move (respec 4).

It also changes the manager's Batch gate path (respec 3, respec 4 for the post-push step):

```mermaid
flowchart TD
    subgraph read
      A[step 1: record pre-sync tip and own-commit patch-ids of each tested open-PR candidate] --> B[checkout.sh task, bottom-up]
    end
    subgraph act
      B -- non-zero exit --> S[task and its dependents leave batch, stay tested, Needs you]
      B -- ok --> D{tip moved and not the recorded head?}
      D -- yes --> P{own-commit patch-ids equal?}
      P -- no --> S2[human-stop: task and dependents leave batch, stay tested, Needs you]
      P -- yes --> C[decide new / update / skipped on post-sync tips]
      D -- no --> C
      C --> E[simplify, suite]
      E --> F[step 4: record again, checkout.sh task, bottom-up]
      F -- no move --> T[tech-lead]
      F -- only top task moved, patch-ids equal --> G[suite re-run once] --> T
      F -- lower task moved, patch-ids differ, or non-zero exit --> H[human-stop, nothing pushed]
    end
    subgraph record
      T --> W[record pushed heads, in_review] --> X[checkout.sh task per pushed task: its origin ref = pushed head]
    end
```

## Acceptance criteria

- [ ] A task checkout whose branch has a local-only commit, with origin advanced by a commit touching other
  files, ends with the branch at a descendant of `origin/<branch>` that contains the local commit's change,
  prints `updated <path> <new tip>`, exits 0, and a plain push of the branch is then a fast-forward. A test
  fails if the call still exits 4.
- [ ] (respec 4) The same, where origin was rewritten (rebased with the same patches onto a new base) and
  the local branch has rework commits above the previous origin tip: the result holds only the rework
  commits above origin's tip; the old-base commits, patch-identical to origin's, are not duplicated.
- [ ] (respec 4) A squash-merged lower branch: the upper task checkout holds the lower branch's
  individual commits under its previous origin tip plus a rework commit above it; origin's upper branch is
  rewritten onto a base holding the lower branch's squash commit and a later commit that deletes a line
  one lower commit added. `checkout.sh task` exits 4, names the branch, and leaves the branch tip, HEAD,
  index, and working tree as before; the deleted line is not back in the tree. The test fails against the
  first implementation (branch tip a1fec1e), which replays the lower commit and exits 0.
- [ ] (respec 4) The replay guard also exits 4 with nothing moved when the checkout had no
  `origin/<branch>` before the call, and on a repeat call after a call that fetched the move and then
  stopped (the branch no longer descends from the checkout's origin tip). A test fails if either case
  replays.
- [ ] (respec 4) A guard read that fails (an ancestry check or the commit list) exits non-zero and leaves
  the branch as it was; a test in the style of the failing-probe tests fails if the failed read is taken
  as a passing guard.
- [ ] (respec 4) A replay that passes the guard and then conflicts exits 4, names the branch, and leaves
  the branch tip, HEAD, index, and working tree as before, with no rebase in progress
  (`.git/rebase-merge` absent). A test fails if the abort is skipped or its failure is ignored.
- [ ] A divergence needing a replay with a dirty tracked tree, or with an untracked file the replay would
  overwrite, still exits 4 before anything moves (snapshot equal before and after).
- [ ] A failing git step in the replay path exits non-zero and leaves the branch as it was (a fail-closed
  case in the style of the existing failing-probe tests).
- [ ] Unchanged: fast-forward, reset on a patch-equivalent rewrite, and no-move behavior and output.
- [ ] (respec 2) No doc under `agents/` (the `tech-lead.md` `description:` frontmatter included),
  `commands/`, `pipelines/`, `references/`, `docs/`, or the `checkout.sh` header still says a divergence
  with local-only commits exits 4, that a plain push suffices without the sync condition, or that only
  agents run `checkout.sh task` on task checkouts.
- [ ] (respec 4) The `checkout.sh` header, the `CHANGELOG.md` entry, and `commands/manage.md` Batch gate
  step 1 say a replay or reset drops commits patch-identical to origin's, and none says it drops every
  commit origin already has; the header's exit 4 line names the replay guard.
- [ ] (respec 4) `commands/manage.md` runs `checkout.sh task` for each task tech-lead pushed, after
  recording its pushed head, and routes a non-zero exit or a tip other than the pushed head to Needs you
  without changing row state; the own-commit list command is a `&&` chain with no `;`.
- [ ] (respec 3) `commands/manage.md` Batch gate step 1 syncs every `tested` open-PR candidate bottom-up
  before deciding new, update, or skipped, recording each task's pre-sync tip and own-commit list before
  its call, so a task whose post-sync tip equals its recorded head is skipped; a stopped sync removes
  that task and every candidate depending on it from the batch, each staying `tested` with the message
  under Needs you, and the batch goes on without them.
- [ ] (respec 3) `commands/manage.md` defines the own-commit check: the ordered patch-ids of
  `origin/<branch>..<branch>` taken before the call (against the pre-fetch `origin/<branch>`) and after
  it; skipped when the post-sync tip equals the pre-sync tip or the recorded head; equal lists proceed;
  unequal lists or a failed command make the task a human-stop (stays `tested`, nothing pushed, under
  Needs you) with its dependents leaving the batch. The Batch gate re-runs no review and no
  acceptance-test after a sync, and `agents/review.md` and the Checkouts table's review row are
  unchanged.
- [ ] (respec 3) `commands/manage.md` step 4 takes a fresh pre-call record and re-checks each update task
  before tech-lead, names what counts as a move (an `updated` line or a tip different from the suite's),
  re-runs the suite at most once and only for a move of the top task whose own-commit check passes, and
  makes a moved lower task, a failed own-commit check, or a non-zero exit a human-stop with nothing
  pushed.
- [ ] (respec 3) `agents/tech-lead.md` states the same rule as `commands/manage.md` (sync in step 1 before
  simplify and suite, a changed own-commit list is a human-stop, re-check before tech-lead; plain push
  suffices only for a branch origin has not moved since) with no wording that contradicts it, and still
  forbids retrying a rejected push with force.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: whether gates re-run after a replay moves a tip, and where the sync sits in the batch.
- Changed: owner chose tests-only (research option A): sync moves to Batch gate step 1, suite re-run once on a second move, delta review only on a changed own commit per `git range-diff`; question deleted.
- Stands: all `checkout.sh` Scope, the diagram, and the script criteria are unchanged.

## Re-spec 2 - 2026-11-15

- Underspecified: Scope assumed a step 4 sync that does not exist at the base, and left open skip and order after the sync, stop handling for dependents, the range-diff ranges and review placement, the step 4 move test and its bound, and two docs (manage.md Checkouts, tech-lead.md frontmatter).
- Changed: step 1 now adds the sync (bottom-up, before new/update/skipped is decided); per-task stop with dependents leaving the batch; range-diff ranges, `<` counts, delta review before simplify from the pre-sync tip; step 4 re-check with one suite re-run for a top-only move, else human-stop; docs list extended. Q50 option A kept.
- Stands: no branch work exists yet; all `checkout.sh` Scope, the state diagram, and the script criteria are unchanged.

## Re-spec 3 - 2026-11-15

- Underspecified: the range-diff forks were taken after `checkout.sh task` had fetched (so a rewritten base always read as changed), and the delta review needed a pre-sync tip the review scratch cannot resolve.
- Changed: per owner Q50 A (tests only), the delta-review re-run is dropped; a patch-id compare of `origin/<branch>..<branch>` recorded before and after each call replaces it, unequal is a human-stop, skipped when the tip is unmoved or equals the recorded head; step 4 takes the same pre-call record.
- Stands: no branch work exists yet; all `checkout.sh` Scope, the state diagram, the script criteria, the stopped-sync and docs Scope are unchanged.

## Re-spec 4 - 2026-11-15

- Underspecified: Scope said to replay every `+` commit `git cherry` finds, which resurrects deleted code after a squash-merged lower PR (review 1 S1); the "commits origin already has are dropped" wording claimed more than a rebase does; and nothing made a task checkout fetch its own pushed head, which any previous-tip rule needs.
- Changed: option (b), the cherry rebase behind a replay guard (previous origin tip exists, branch descends from it, every `+` commit above it, else exit 4 with nothing moved); squash, no-tip, repeat-call, and failing-read criteria; manage.md syncs each pushed task's checkout after tech-lead; patch-identical wording; `&&` in the own-commit command; `ahead` global comment.
- Stands: branch a1fec1e's replay, `undo_replay`, abort path, guards, the manage.md steps 1, 2, 4 and tech-lead.md prose, and its tests for criteria 1, 2, and 4-6 and the docs criteria; the conflict-path tests need a local commit above the previous tip.

## Rework 1 - 2026-11-15 (review)

Review bounced at tip a1fec1e997aeb0fc9d74725beee83652c557d133 (spec gap S1, reports/ENG-036-review-1.md); the ticket was re-specced
(Re-spec 4, spec-gate 4 READY, reports/ENG-036-spec-gate-4.md). Review and acceptance-test had not passed this branch before. Criteria are the
`(respec 4)` ones above; Re-spec 4 lists which the branch already meets.

Findings:

- scripts/checkout.sh `decide_reconcile` / `replay`: no guard; the cherry rebase can resurrect deleted code after a squash-merged lower PR.
- tests/acceptance/test_checkout.py: conflict and abort tests (`rewrite_origin_with_a_clashing_patch`) put the only `+` commit at the previous tip and will hit the guard's exit 4 instead of the rebase.
- Wording "already has" / "already on origin" in the checkout.sh header, CHANGELOG.md and manage.md step 1 must say patch-identical.
- commands/manage.md: no post-push sync; the own-commit command uses `;` instead of `&&`.

Required fixes:

- [x] Add the fail-closed guard exactly as Re-spec 4 specifies (previous `refs/remotes/origin/<branch>` recorded before `fetch_origin`, passed to `decide_reconcile`; replay only when it exists, the branch descends from it and every `+` commit is above it; otherwise exit 4 with nothing moved; guard reads fail closed).
- [x] Add the squash-merged-lower-branch test (exits 4, nothing changes, deleted line not resurrected; fails against a1fec1e), plus the no-tip, repeat-call and failing-guard-read tests; rework the conflict/abort tests so a conflicting local commit sits above the previous tip.
- [x] Say "patch-identical" in the checkout.sh header, CHANGELOG.md and manage.md step 1.
- [x] manage.md: add the post-push `checkout.sh task` sync per Re-spec 4; use `&&` in the own-commit command; keep tech-lead.md in agreement.
- [x] Fold the `ahead` global comment and make `assert_replay_aborted` used by both conflict tests or neither.
- [x] Gate-3 notes: say a patch-id mismatch from shifted context is an expected, fail-safe stop (manage.md); set a committer identity in tests. (Identity: tests/acceptance/fixture.py `Scratch` already sets user.name and user.email through GIT_CONFIG_GLOBAL for every test and checkout.sh call; no change needed.)

## Rework 2 - 2026-11-15 (review, text)

Review bounced at tip 661567f3c29ced67a012c329a40b163fb0709452 on one text finding (reports/ENG-036-review-2.md, B1); everything else passed.
Scope above now carries the corrected reason `(rework 2)`.

Findings:

- commands/manage.md:888-890 (step 4 "Record origin's tip"): the stated reason is false (every `checkout.sh task` call runs `fetch_origin`; the next rework would not stop on the guard). The step only narrows what the guard lets through. (text)

Required fixes:

- [ ] Replace that sentence in commands/manage.md (from "Tech-lead pushes" through "last fetched.") with exactly: "Tech-lead pushes from its scratch, so until a later `checkout.sh` call fetches, the task checkout's `origin/<branch>` is a tip from before the push; the replay guard (step 1) measures local-only commits against the origin tip the checkout last fetched, and with the pushed head there it replays only commits made after the push." Change nothing else; keep agents/tech-lead.md in agreement if it repeats the old reason.
