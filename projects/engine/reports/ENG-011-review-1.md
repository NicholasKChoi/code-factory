# ENG-011 review 1

- Branch: eng-011-rework-push-owner, tip 35c8d2786b520dd283f924d3bf62ce25436c8e31, base origin/main (9caa17e)
- Diff: CHANGELOG.md, agents/tech-lead.md, commands/manage.md, docs/guide.md, migrations/006-pr-head-sha.md, templates/REPO.md (+89/-33). CONTEXT.md edited in the state dir (not on the branch); checked there.

## Verdict: REQUEST CHANGES

## Blocking findings

1. `commands/manage.md:765-766` (with `agents/tech-lead.md:80-83`) - correctness / invariant (Rules agree across agents) - manage.md's Blockers branch says "the tasks stay `tested` and nothing is pushed, so an update PR stays at its old head". That branch also receives tech-lead's `NEEDS HUMAN REVIEW - no PRs opened` for a non-fast-forward rejection, and tech-lead step 3 pushes bottom-up and stops with "push nothing further", so every update branch below the rejected one has already been pushed. Its PR head moved, but the manager believes nothing was pushed: it records no `headSha` for it, launches no rebase for open PRs above it, and restarts no CI wait. The stale `headSha` is then babysit's expected head, and agents/babysitter.md:21-22 stops on "a head SHA different from the expected one", so babysitting that PR is broken until a rerun of the batch. The tech-lead report on that path names only the rejected branch, so the manager cannot learn what was pushed. - Direction: in tech-lead.md step 3, the rejection report also lists each branch already pushed in this run with the SHA pushed and whether it was new or update; in manage.md step 4 Blockers, limit "nothing is pushed" to blockers and hotspots found before pushing, and for a non-fast-forward stop record each reported pushed update's SHA as its PR's `headSha` and rebase open PRs above it (Rebases). (An atomic `git push --atomic origin <b1> <b2> ...` would make "nothing is pushed" true instead, but it departs from the ticket's bottom-up push wording, so that route needs the ticket changed.)

2. `commands/manage.md:761-763` - concurrency - "start babysitting the bottom new PR ... and for each update PR start `ci-wait.sh` again on its pushed head (Mode: `babysit <PR>`)" starts overlapping babysit chains. Mode `babysit` (manage.md:822) walks up the stack on GREEN ("move to the next PR up the stack"). Concrete case: a batch with update PR U at the bottom and new PR N stacked on it. The manager starts a chain at N (bottom new PR) and a chain at U; U goes green and its chain moves up to N, so two `ci-wait.sh` loops run on N and, on a red check, two babysitters run on N at once. They share `openPRs.<N>.rerunTally` (lost increment, double rerun) and can both try a FIXED push. The same happens with two update PRs in one stack (the lower chain reaches the upper one). - Direction: replace the clause with "start babysitting once per stack, at the lowest PR the run pushed (new or update), on its pushed head, if `babysit` is true; Mode `babysit` walks up from there". Each update PR in the stack still has CI awaited on its new head when the chain reaches it, which meets the ticket's step 4 requirement.

3. `commands/manage.md:651-652` - contract (text) - Mode `drive` still says "start babysitting (below) for each batch that opens PRs". An update-only batch opens no PR, so this sentence tells a drive to skip the CI wait that Batch gate step 4 starts for update PRs. That contradicts the new rule ("Rules agree across agents"). The diff does not touch this line, but the grep the ticket's Scope asks for should have found it. - Replacement text, verbatim: "If `babysit` is true, start babysitting (below) for each batch that opens or updates PRs, without blocking on it." Facts kept: the babysit-true condition, starting per batch, and not blocking.

## Spec gaps

None blocking. The implementer's out-of-scope finding is real and goes to the manager. Batch gate step 1 requires every dependency to be in the batch or `integrated`. So a reworked upper task whose lower PR is still `in_review` can never join a batch, and its update is never pushed (manage.md:730-731). Only a reworked bottom task, or a task whose dependencies have merged, gets an update. A follow-up ticket should let an update task's dependencies be open-PR rows.

## Acceptance criteria

1. (respec 1) Update vs skip, where the head lives, its writers, and the fill rule: **pass**. manage.md:730-734 covers new, update, and skip. manage.md:775-781 covers `headSha`, its three writers, and the `gh pr view --json headRefOid` fill before step 1. manage.md:804 and manage.md:824-828 cover the rebase and FIXED writers.
2. (respec 1) Plain fast-forward push, no second PR, whole body rewritten, no other pusher, force stays with rebase: **pass**. tech-lead.md:78-90; manage.md:767-770 and 773-774. implementer.md:101 and docs.md:50 say "Do not push". Babysitter pushes only mechanical fixes.
3. (respec 1) Footer lists the whole open stack from graph rows: **pass**, tech-lead.md:91-93.
4. (respec 1) Mixed batch pushes bottom-up and creates only new PRs: **pass**, tech-lead.md:78-86.
5. Blocker or hotspot pushes nothing and leaves update PRs at the old head; non-fast-forward is a human-stop, never forced: **fail** as worded in manage.md. The blocker and hotspot half holds (tech-lead.md:68-69; manage.md:765-766). The non-fast-forward case is a human-stop with no force, but it can push update branches first, and manage.md then wrongly states nothing was pushed (finding 1).
6. CI awaited on the new head and the stack above rebased after an update push: **pass on wording, but blocking finding 2**. manage.md:761-764 and 802-803. CI wait is conditioned on `babysit: true`, the same as for new PRs; I accept that deviation (see notes).
7. No remaining sentence says tech-lead pushes only to open PRs, or that no PR exists at simplify: **pass** by my grep across commands/, agents/, pipelines/, references/, docs/guide.md and README.md. manage.md:651 still conflicts on a related point (finding 3).
8. (respec 2) Migration and naming: **pass**. migrations/006-pr-head-sha.md has `required: no` on line 1, changes nothing (idempotent), and keeps every value. templates/REPO.md has `stateVersion: 6`. State-dir CONTEXT.md names `openPRs.<PR>.headSha`. The name is the same in manage.md, CHANGELOG.md and the migration.
9. CHANGELOG entry, lint and unit: **pass**. The `## Unreleased` entry is present. `commands.lint` passes (bash -n and py_compile). `commands.unit`: 71 tests ran, OK, 18 skipped (discord.py is not installed, a known gap).
10. No INVARIANTS regressions: **fail** on "Rules agree across agents" (findings 1 and 3).

Ticket type is Bug. The changes are prose only and no executable check exists, which the ticket and the implementer report both say. I accept the missing failing-at-base regression test, as the ENG-012 review did. No pre-existing test was edited.

## Invariants touched

- Rules agree across agents: **does not hold**. Findings 1 and 3 break it; everything else agrees: the push rule, the update rule, "off origin until tech-lead pushes them" in review.md, spec-gate.md, ticket.md and common.md, and the rebase force-push rule.
- Merging stays gated: **holds**. Only pushes were added. `gh pr create` stays in tech-lead and runs for new tasks only. Nothing new calls ready or merge.
- State upgrades are never skipped: **holds**. Migration 006 is present and `stateVersion` is 6.
- Plugin paths stay portable: **holds**. No absolute paths.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff contains no UI.

## Non-blocking notes

- The `babysit: true` condition on the update CI wait is a reasonable reading of Mode `babysit` ("When `babysit` is false, the factory never watches CI on its own").
- A `tested` task whose tip equals its recorded head is skipped and stays `tested` with no exit. The ticket's diagram asks for this, but such a task is never moved back to `in_review` and never babysat again. Spec owner: consider "set it back to `in_review`".
- manage.md:770 Batch gate step 5 says "merge the opened PRs that qualify". Updated PRs reach Auto-merge through babysit GREEN, so this is harmless, but "opened or updated" would be exact.
- Line wrapping: the CHANGELOG.md entry (the line "babysitter fix, and a rebase, restarts CI wait ...") and manage.md:749 run past the file's usual wrap width.
- The implementer's second out-of-scope finding stands: no step removes `openPRs.<PR>` entries for merged PRs (manage.md:629 only says "Update").

## Coverage

- I reviewed all six changed files in full, plus surrounding context: manage.md Gate order, `run` step 0, Mode `drive`, Batch gate, Auto-merge, Rebases and Mode `babysit`; all of tech-lead.md; babysitter.md, rebase.md, implementer.md, docs.md; earlier migrations 002 and 003; and upgrade.md "Writing a migration".
- REPO.md Review checklist: I applied Every diff and Engine prompts. Scripts, Bot and Hook do not apply.
- LESSONS.md is empty. REVIEW.md does not exist. The LSP tool is not applicable (prose).
- I could not verify the ticket's Unverified assumptions (checkout.sh reconciliation against a real GitHub origin, and `gh pr edit` body replacement). They are for the reviewer of the PR.
