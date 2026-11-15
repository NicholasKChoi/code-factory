# ENG-011: Name tech-lead as the pusher of rework commits to a branch with an open PR

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; State upgrades are never skipped
- **Unverified assumptions**: `checkout.sh task` reconciles a task checkout onto an `origin/<branch>` that moved (a babysitter FIXED commit, or a rebase-agent rewrite) so the implementer's rework commits sit on top of it and a later plain `git push` is a fast-forward; the scripts' acceptance tests fake origin with a local bare repo, not GitHub. `gh pr edit <n> --body-file <file>` replaces the whole body of an open draft PR; `gh pr view <n> --json headRefOid` returns the PR's current head SHA (used only to fill a missing recorded head)
- **LOC estimate**: 70 (prose edits in commands/manage.md and agents/tech-lead.md, one migration note, plus one sentence each in agents/implementer.md and agents/babysitter.md if needed; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md "(standalone bug) No prompt names who pushes rework commits to a branch whose PR is already open" (M1 design pass 2026-11-14)

## Context

A task with an open PR can go back to `rework` (babysitter ESCALATE with a scoped defect, manage.md `Mode: babysit`; a human-stop answer routed to rework). The implementer commits locally and never pushes (agents/implementer.md), the task re-enters review, acceptance-test, and the batch gate, but the batch gate says "Skip tasks that already have a PR" (commands/manage.md, Batch gate), and tech-lead is the only agent that pushes task branches and only in its "open the stacked drafts" path. So after a passed rework nothing pushes the commits: the PR stays at the old head, CI never runs on the fix, babysit restarts on a head that did not change, and the PR body's reviewer guide goes stale.

### Cause

Two statements that are each right alone leave a gap: `commands/manage.md` Batch gate step 1/last line (skip tasks with a PR) and `agents/tech-lead.md` "No blockers or untested hotspots" (push and create only as part of opening). Tech-lead step 2 already says "update an existing PR instead of duplicating it", so the pusher it can be is already half-named; the manager just never hands it such a task. Tests and gates did not catch it: these are prompts with no executable check, and a rework on an `in_review` task is rare.

### Rule

Tech-lead stays the only agent that pushes task branches (a plain push, never force; force-with-lease stays the rebase agent's alone). A `tested` task with an open PR whose branch tip differs from the PR head SHA the manager last recorded is not skipped by the batch gate: it joins a tech-lead run as an update. Tech-lead pushes the branch (fast-forward), skips `gh pr create`, and rewrites the whole PR body from the current diff (owner decision: the body is regenerated, not appended to; an owner edit to the body is overwritten). Pushing a branch is not in the Merging-stays-gated set (create, ready, merge), so the gate holds.

The row's `branchTip` cannot hold the recorded PR head: manage.md also writes it for local commits (simplify's "Record the new tips"). The recorded head goes in `checkpoint.json` `openPRs.<PR>.headSha`, beside `rerunTally`, which the manager already keeps per open PR.

## Scope

- `commands/manage.md` Batch gate:
  - step 1 (Batch) and the closing line "Skip tasks that already have a PR": a `tested` task whose row has an open PR is an update when its branch tip (in its task checkout) differs from the PR head SHA the manager last recorded for that PR; it joins the batch as an update. A `tested` task with a PR whose tip equals the recorded head is skipped. Keep the separate `low`-risk simplify skip as it is; it is unrelated to this rule.
  - The recorded PR head: a new key `checkpoint.json` `openPRs.<PR>.headSha`, the PR head commit SHA as a string (absent means unknown), written by the manager each time it learns the PR head moved: after tech-lead pushes (new and update), after a babysitter FIXED (the new SHA it already logs), and after each rebase-agent rewrite of a PR branch (Rebases already records new tips). When the key is absent for an open PR, the manager fills `headSha` once from `gh pr view <n> --json headRefOid` before deciding. The babysit "expected head SHA" reads the same value.
  - step 2 (Simplify): the sentence "No PRs exist yet, so nothing is pushed" becomes untrue for an update task; state that simplify pushes nothing in either case.
  - step 4 (Tech-lead): the brief marks each task as new or update; on no blockers, record each pushed head (above), record a PR on the row only for new tasks, set or keep `in_review`, and restart `ci-wait.sh` on the pushed head for each update PR. The babysit ESCALATE line ("Restart babysitting after it clears the gates") names the update push, not the gate clearing, as the restart point.
  - Rebases: when an update push moves a branch that has open PRs above it that are not in the batch, launch `code-factory:rebase` for the stack above, as the section already does for a moved branch.
- `agents/tech-lead.md`: "Load", "Blockers found", "Open the stacked drafts" steps 2-5, and the PR body section:
  - per task, new means push, `gh pr create`, body; update means push (no new commits, no force), no `gh pr create`, and `gh pr edit --body-file` with the whole body rewritten from the current diff: every section of the PR body template (Summary, Merge risk, Review focus, Preview checks, Reviewer guide, Invariants and scope, stack footer) regenerated, nothing kept from the old body.
  - In a mixed batch (update tasks with new tasks above them), pushes go bottom-up across all tasks in the batch, and only new tasks get `gh pr create`.
  - The stack footer of every PR the run writes or edits lists every open PR in that dependency stack, taken from the graph rows (`pr` cells of the task's dependency chain and the tasks stacked on it), not only the PRs in the batch.
  - A blocker or untested hotspot on a run that includes update tasks pushes nothing for any task, as for new ones; the report wording ("no PRs opened") covers update PRs left at their old head.
  - The description frontmatter line "pushes the task branches and opens one stacked draft PR per task" must still be true.
- `agents/tech-lead.md` step 3 text on non-fast-forward: an update push rejected as non-fast-forward stops the batch like a new one (a human-stop), never retried with force.
- `agents/implementer.md` ("Do not push") and `agents/babysitter.md` (mechanical FIXED push to the PR head): change only a statement that contradicts the rule. Babysitter's mechanical push stays as is; the unmoved-local-branch case is covered by `checkout.sh task` reconciliation (Unverified assumptions). ENG-012 also edits agents/babysitter.md on other lines; whichever lands second may need a rebase.
- Readers per CLAUDE.md and Rules-agree: grep `commands/`, `agents/`, `pipelines/`, `references/`, `docs/guide.md`, and `README.md` for statements about who pushes, "no PRs exist yet", "update an existing PR", `openPRs`, the Gate order table row for `in_review`, and the babysit ESCALATE line; fix each one the rule makes untrue. Scope names the statements, not their replacement text.
- State format: the new `openPRs.<PR>` key changes `checkpoint.json`, so per CLAUDE.md add a migration in `migrations/` (next free number, 006 today; another ticket that bumps `stateVersion` first moves it) and bump `stateVersion` in `templates/REPO.md`. Existing state needs no rewrite, because a missing `headSha` is filled on first read (above); the migration is `required: no`, documents the key, and says a missing value is filled on first read. CONTEXT.md, the line listing `checkpoint.json` keys (`openPRs`, `retro`, `milestone`), gains the `openPRs.<PR>.headSha` key in the same change. No REPO.md field changes.
- Add an entry to `CHANGELOG.md` `## Unreleased`.
- Existing tests: none depend on this prose (`tests/acceptance/` covers scripts only); no test edits expected. The implementer confirms by search and lists any test it edits.

**Out of scope:** letting the manager or the implementer push; force-push by tech-lead; preserving owner edits to a PR body on an update; auto-un-drafting or re-running review gates for the PR; rebasing local-only (no PR) upper tasks; a new script or `scripts/graph.sh` status; changing `reworkCap` or the rework routing.

## Diagrams

Changes a core control loop (the batch gate and the rework path), so a state diagram:

```mermaid
stateDiagram-v2
    in_review --> rework: babysit ESCALATE (scoped defect) or owner answer
    rework --> needs_review: implementer commits locally, no push
    needs_review --> reviewed: review
    reviewed --> tested: acceptance-test
    tested --> tested: batch gate skips, tip equals recorded PR head
    tested --> in_review: tech-lead update run pushes branch, rewrites PR body, no new PR, records head
    tested --> tested: tech-lead blockers or hotspots, nothing pushed
    in_review --> in_review: rebase agent re-bases PRs above a moved branch, records heads
```

## Acceptance criteria

- [ ] (respec 1) Reading commands/manage.md and agents/tech-lead.md alone, a `tested` task with an open PR whose branch tip differs from the PR head SHA the manager last recorded is handed to tech-lead as an update, not skipped; one whose tip equals the recorded head is skipped. manage.md names where the recorded head lives and every event that writes it (tech-lead push, babysitter FIXED, rebase), and says how a missing value is filled.
- [ ] (respec 1) Both prompts state that tech-lead pushes an update task's branch as a plain fast-forward push, creates no second PR, and rewrites the whole PR body from the current diff, keeping nothing from the old body; no prompt lets any other agent push rework commits, and force-push stays rebase-agent-only.
- [ ] (respec 1) agents/tech-lead.md states that the stack footer of every PR a run writes or edits lists every open PR in its dependency stack from the graph rows, not only the batch's PRs.
- [ ] (respec 1) agents/tech-lead.md states that in a batch mixing update and new tasks, pushes go bottom-up across the whole batch and only new tasks get `gh pr create`.
- [ ] (rework 1) Both prompts state that an update run with a blocker or an untested hotspot pushes nothing and leaves the PR at its old head; that a non-fast-forward rejection is a human-stop, never retried with force; and that on such a rejection tech-lead's report lists every branch it already pushed with its SHA, the manager records those `headSha` values, and rebases the PRs above them.
- [ ] (rework 1) After a successful update push, manage.md says CI is awaited on the new head and the stack above is rebased when the moved branch has open PRs above it; babysitting starts once per stack, at the lowest PR the run pushed (new or update), and walks up on GREEN, never two chains onto one PR; Mode `drive` says to start babysitting for each batch that opens or updates PRs.
- [ ] No sentence in `commands/`, `agents/`, `pipelines/`, `references/`, `docs/guide.md`, or `README.md` still says tech-lead pushes only when opening PRs or that no PR exists at the simplify step regardless of task (a doc-wording check scoped to those paths, run by the implementer's grep and reported).
- [ ] (respec 2) A new migration in `migrations/`, numbered one above the last, follows commands/upgrade.md "Writing a migration" (`required: no` in its first five lines, idempotent, keeps every owner value), documents the `openPRs.<PR>.headSha` key and that a missing value is filled on first read; `templates/REPO.md` `stateVersion` equals its number; CONTEXT.md's `checkpoint.json` key list names `headSha`; every prompt and the migration use that one name.
- [ ] CHANGELOG.md `## Unreleased` has an entry for the change; `commands.lint` and `commands.unit` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the PR-body behavior on update (owner question), which tip decides "nothing new", which PRs the stack footer lists, and ordering in a batch mixing update and new tasks.
- Changed: owner answer folded in (whole body rewritten); update rule is branch tip versus a recorded PR head kept in `checkpoint.json` `openPRs.<PR>` (not `branchTip`, which simplify also writes), so a migration is now in scope; footer lists the whole open stack; mixed batches push bottom-up and create only new PRs. Criteria 1-4 and 8 tagged.
- No branch exists, so no branch work is affected.

## Re-spec 2 - 2026-11-15

- Underspecified: the Invariants field omitted "State upgrades are never skipped", and the new checkpoint key had no fixed name or value.
- Changed: key fixed as `openPRs.<PR>.headSha` (string, absent means unknown); CONTEXT.md gains it; criterion 8 now says the migration documents the key and the fill-on-first-read rule (it cannot record a per-PR value).
- No branch exists, so no branch work is affected.

## Rework 1 - 2026-11-15 (review)

Review bounced tip 35c8d2786b520dd283f924d3bf62ce25436c8e31 (report reports/ENG-011-review-1.md). No earlier gate had passed it.

Findings:
1. `commands/manage.md:765-766` with `agents/tech-lead.md:78-83`: manage.md's Blockers branch says nothing is pushed and an update PR stays at its old head, but on a non-fast-forward rejection tech-lead has already pushed the branches below it. The PR head moves with no `headSha` recorded, no rebase of the PRs above, no CI wait; the babysitter then stops on a head mismatch (`babysitter.md:21-22`).
2. `commands/manage.md:761-763`: babysitting starts at "the bottom new PR" and again for "each update PR", while Mode `babysit` walks up on GREEN (`manage.md:822`). With an update PR at the bottom and a new PR on top, two chains run on the new PR, share one rerunTally, and may both push a FIXED.
3. `commands/manage.md:651-652`: Mode `drive` says "start babysitting (below) for each batch that opens PRs", which skips an update-only batch.

Required fixes:
- [x] tech-lead's non-fast-forward rejection report lists every branch it already pushed with its SHA; manage.md has the manager record those `headSha` values and launch the rebase for PRs above (agents/tech-lead.md, commands/manage.md Blockers branch).
- [x] Start babysitting once per stack, at the lowest PR the run pushed (new or update), and let it walk up (commands/manage.md batch gate step 4).
- [x] Replace the sentence at commands/manage.md:651-652 with: "If `babysit` is true, start babysitting (below) for each batch that opens or updates PRs, without blocking on it."
- [x] Add a CHANGELOG note only if the behavior text there changes; rerun `commands.lint` and `commands.unit`.

## Rework 2 - 2026-11-15 (review, text)

Review 2 (reports/ENG-011-review-2.md) bounced tip 247e2c058dcbaa1ade838ccbab1d30f63d8aac69. Finding: `commands/manage.md:765-768` (text): after a non-fast-forward rejection the already-pushed update tasks stay `tested` with no babysitting, so step 1 skips them for good, CI never runs on the new head, and the task above cannot batch. Contradicts the diagram and criterion 6.

Required fixes:
- [ ] (text) In commands/manage.md, replace the sentence beginning "A non-fast-forward rejection is a human-stop too" with: "A non-fast-forward rejection is a human-stop too, but tech-lead has already pushed the branches below it and lists each with its SHA: record each pushed update's SHA as its PR's `headSha`, set those tasks `in_review`, start babysitting at the lowest of them if `babysit` is true, and rebase the open PRs above it (Rebases); a pushed new branch has no PR yet and stays `tested`." If CHANGELOG.md states this path, it must state the same facts.
- [ ] Rebase the branch onto origin/main (0047ee1), resolving the CHANGELOG.md conflict by keeping both entries (mechanical; no change to the branch's own content).
