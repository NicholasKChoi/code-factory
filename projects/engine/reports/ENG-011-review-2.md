# ENG-011 review 2

- Branch: eng-011-rework-push-owner, tip 247e2c058dcbaa1ade838ccbab1d30f63d8aac69, base origin/main at
  merge base 9caa17e. origin/main has since moved to 0047ee1.
- Mode: full review, covering the Rework 1 fixes (35c8d27..247e2c0) and the whole diff
  (origin/main...HEAD).
- Changed files: CHANGELOG.md, agents/tech-lead.md, commands/manage.md, docs/guide.md,
  migrations/006-pr-head-sha.md, templates/REPO.md (+97/-35). CONTEXT.md is checked in the state dir.

## Verdict: REQUEST CHANGES

## Blocking findings

1. `commands/manage.md:765-768` - correctness - The non-fast-forward branch now records each pushed
   update's SHA as its PR's `headSha`, but it never moves those tasks out of `tested` and never starts
   babysitting them. Two things follow:
   - Step 1 (manage.md:729-733) skips any task whose tip equals its recorded head. So when the owner
     approves a rerun, the batch skips each pushed update task, and the task stays `tested` for good.
     It is not `in_review`, so Mode `babysit` never watches CI on the new head. Auto-merge needs
     `ci-wait.sh` to have exited 0 on the current head (manage.md:787), so the PR can never
     auto-merge.
   - The rejected task above it depends on a task that is now neither in the batch nor `integrated`,
     so step 1 cannot batch it either.

   Before this rework the recorded head stayed stale, so a rerun re-batched the task and recovered.
   Recording `headSha` without setting the status is new in 247e2c0.

   This contradicts the ticket. Its diagram says "tested --> in_review: tech-lead update run pushes
   branch ... records head". Criterion 6 says that after a successful update push, CI is awaited and
   babysitting starts at the lowest PR the run pushed. The pushes made before the rejection are
   successful update pushes.

   Direction (text): replace "A non-fast-forward rejection is a human-stop too, but tech-lead has
   already pushed the branches below it and lists each with its SHA: record each pushed update's SHA
   as its PR's `headSha` and rebase the open PRs above it (Rebases); a pushed new branch has no PR
   yet." with:

   "A non-fast-forward rejection is a human-stop too, but tech-lead has already pushed the branches
   below it and lists each with its SHA: record each pushed update's SHA as its PR's `headSha`, set
   those tasks `in_review`, start babysitting at the lowest of them if `babysit` is true, and rebase
   the open PRs above it (Rebases); a pushed new branch has no PR yet and stays `tested`."

   Facts the replacement keeps: it is a human-stop; tech-lead already pushed the branches below the
   rejected one; it lists each with its SHA; each pushed update's SHA is recorded as `headSha`; the
   open PRs above are rebased; a pushed new branch has no PR yet. Fact it adds: the status of a
   pushed new task (`tested`). If the implementer edits CHANGELOG.md for this, it must still state
   the same facts.

## Rework 1 required fixes

- Fix 1 (the rejection report lists pushed branches with SHAs; the manager records `headSha` and
  rebases above): landed. See agents/tech-lead.md:80-84 and commands/manage.md:765-768. It is
  incomplete, though, and that gap is blocking finding 1.
- Fix 2 (babysit once per stack, at the lowest PR pushed, then walk up): landed at
  commands/manage.md:760-763. Mode `babysit` "move to the next PR up the stack" (manage.md:824)
  agrees with it.
- Fix 3 (Mode `drive` sentence): landed verbatim at manage.md:651.
- Fix 4 (CHANGELOG, lint, unit): the CHANGELOG entry was updated and matches the code. The lint and
  unit results are below.

## Spec gaps

None blocking. The review 1 spec gap is still open and belongs to the manager: step 1 requires every
dependency to be in the batch or `integrated`, so an update task whose lower PR is still open can
never join a batch.

## Acceptance criteria

1. (respec 1) Update vs skip, where the head lives, its writers, the fill rule: **pass**.
   manage.md:729-733 and 777-783 cover them, Rebases at 804-807, and FIXED at 829-830.
2. (respec 1) Plain fast-forward push, no second PR, whole body rewritten, no other pusher, force
   stays with rebase: **pass**. See tech-lead.md:78-91 and manage.md:773-775. implementer.md and
   docs.md still say "Do not push". The babysitter pushes only mechanical fixes. rebase.md:40 is the
   only force push.
3. (respec 1) The stack footer lists the whole open stack from the graph rows: **pass**,
   tech-lead.md:93-95.
4. (respec 1) In a mixed batch, pushes go bottom-up and only new tasks get a PR created: **pass**,
   tech-lead.md:78-87.
5. (rework 1) Blocker or hotspot pushes nothing; non-fast-forward is a human-stop, never forced; the
   rejection report lists pushed branches with SHAs; the manager records `headSha` and rebases above:
   **pass as worded**. See tech-lead.md:62-69 and 80-84, and manage.md:764-768. The path it creates
   leaves the pushed tasks stranded (blocking finding 1).
6. (rework 1) CI awaited on the new head, the stack above rebased, babysit once per stack from the
   lowest pushed PR with no two chains on one PR, and `drive` covering update batches: **fail**. The
   no-blockers path (manage.md:760-764) and the `drive` line (651) pass. The update pushes made
   before a non-fast-forward rejection get no CI wait and no babysitting (blocking finding 1).
7. No sentence still says tech-lead pushes only when opening PRs, or that no PR exists at
   simplify: **pass**. I grepped commands/, agents/, pipelines/, references/, docs/guide.md and
   README.md. Three lines remain, and all are still true:
   - suite.md:3 says "before the tech-lead gate opens PRs".
   - README.md:48 says "caught before tech-lead opens the PRs".
   - implementer.md and docs.md say "Never opens PRs".
8. (respec 2) Migration and naming: **pass**.
   - migrations/006-pr-head-sha.md has `required: no` on line 1, changes nothing, and keeps every
     value.
   - templates/REPO.md has `stateVersion: 6`.
   - The state-dir CONTEXT.md:31 names `openPRs.<PR>.headSha`, and the name is the same everywhere.
   - 006 is still the next free number on origin/main (0047ee1).
9. CHANGELOG entry, lint and unit: **pass** for the diff.
   - `commands.unit`: 71 tests ran, OK, 18 skipped (discord.py is missing, a known gap).
   - `commands.lint`: `bash -n` and py_compile pass. shellcheck is now installed and exits 1 on one
     warning, SC2155 at scripts/drive-loop.sh:59. That file is not in the diff; origin/main 0047ee1
     fixed the warning after this branch's base, so a rebase clears it.
10. No INVARIANTS.md regressions: **fail**, through finding 1 (Rules agree: the ticket's state
    machine against manage.md).

The ticket type is Bug, but the change is prose only and there is no executable check, as both
reports say. I accept that no regression test fails at the base, as review 1 did. No pre-existing
test was edited.

## Invariants touched

- Rules agree across agents: **does not hold**, because of finding 1. Everything else agrees:
  - tech-lead and manage.md now agree on what is pushed before a rejection;
  - `drive` matches step 4;
  - babysitter.md:16-22 takes the expected head from `headSha`;
  - rebase.md stays the only force pusher;
  - docs/guide.md:141 and 226 match.
- Merging stays gated: **holds**. No new create, ready, or merge call. `gh pr create` runs for new
  tasks only.
- State upgrades are never skipped: **holds** (migration 006, `stateVersion: 6`).
- Plugin paths stay portable: **holds**.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- The branch needs a rebase. origin/main 0047ee1 changes CHANGELOG.md, and `git merge-tree` reports
  a content conflict there.
- After a non-fast-forward stop, the babysit chain from the fix in finding 1 walks up into the
  rejected update PR. That PR is still at its old head with its task `tested`, so an ESCALATE there
  would try `in_review → rework` from the wrong status. Worth a "walk up only through `in_review`
  tasks" clause if the spec owner agrees.
- One race is still possible with two chains on one PR:
  1. A lower PR A goes GREEN but does not qualify for auto-merge, and goes under Needs you.
  2. The chain moves on to B, above it.
  3. The owner routes A to rework.
  4. A's update run starts a new chain at A, which reaches B while the old chain is still on B.

  The window is small, since a rework cycle is far longer than a CI run. "Start babysitting unless a
  chain already runs on that stack" would close it.
- tech-lead.md:76-77 lets tech-lead reclassify a branch marked new as an update. manage.md:760 then
  records a PR "only for new tasks", meaning tasks the manager marked new. The tech-lead report
  already says `new` or `update` per PR (tech-lead.md:174-176), so "record a PR on the row only for
  tasks tech-lead reports as new" would be exact.
- The review 1 notes still stand:
  - Batch gate step 5 should say "opened or updated PRs".
  - A skipped `tested` task never returns to `in_review`.
  - No step removes `openPRs.<PR>` for merged PRs.
- Wrapping: CHANGELOG.md line 14 is 142 chars and manage.md:651 is 225 chars. The implementer report
  says the CHANGELOG line was rewrapped, but it was not. manage.md already has 54 lines over 104
  chars, so this is minor.

## Coverage

- Files reviewed: all six changed files in full, plus the context they touch:
  - manage.md: Gate order, `run` step 0, Owner answers, Mode `drive`, Batch gate, Auto-merge,
    Rebases, Mode `babysit`;
  - all of tech-lead.md;
  - babysitter.md, rebase.md, implementer.md;
  - scripts/checkout.sh reconcile (lines 345-395), checked against tech-lead.md:85-87 ("reconciles
    each task branch onto a moved `origin/<branch>` before new commits land"). That holds:
    fast-forward or reset when there are no local-only commits.
- Applied: spec-checklist.md (all items); INVARIANTS.md entries for agents/commands/templates/
  migrations; REPO.md Review checklist "Every diff" and "Engine prompts". The Scripts, Bot and Hook
  sections do not apply.
- LESSONS.md has no entries. REVIEW.md does not exist. LSP does not apply (prose).
- Not verifiable here: the ticket's Unverified assumptions (`gh pr edit --body-file` replacing the
  body, and reconciliation against a real GitHub origin).
