# ENG-167: Restart babysitting on each PR a Rebases push moves

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 40 (prose edits in `commands/manage.md` Rebases, Mode `babysit`, and the Chore budget bullet; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "A milestone PR whose CI finishes after a rebase is never considered for Auto-merge again"

## Context

Prose only: no script or code changes. `commands/manage.md` Rebases records each pushed child's new `headSha` and starts no babysitting, so a PR whose head a rebase moved has no caller left to wait on its checks and merge it on GREEN.

Auto-merge has three callers (Batch gate step 5, babysit GREEN, the open-PR pass), and the pass takes only `milestone=none` rows, so a rebased milestone PR (a stack PR rebased by a tech-lead update push, a babysitter FIXED, or an Auto-merge of the PR below it) is considered again only if the walk that rebased it happens to reach it. It then sits as a draft, and the Chore budget counts it as waiting on a human.

### Cause (from the RCA)

Not an RCA; traced here. `commands/manage.md` `### Rebases`: its per-caller exit handling ("Record each `pushed <child> <sha> from <old>` line's `<sha>` as that PR's `openPRs.<PR>.headSha`", then exit 0 "launch no agent") ends after recording the head. `### Open-PR pass` ("Candidates are the graph rows with `milestone=none`") never lists a milestone row. Mode `babysit` is started only by Batch gate step 4 and the FIXED/ESCALATE restart. The tests do not catch it because the manager's procedure is prose that no test runs.

### Evidence

Run logs of the project: `reports/run-20261125-1904.md` (#211 declined `checks-failed`, no checks, DIRTY), `reports/run-20261125-2239.md` (#211 and #212 drafts after the rebase, checks pending), `reports/run-20261127-1428.md` and `reports/run-20261127-150254.md` (both still open drafts, chores held by the chore budget), then merged by a hand-run babysit.

### Ruled out

A bug in `scripts/rebase.sh` or `scripts/merge.sh`: they do what their headers state; the missing step is the manager's. Same defect elsewhere: the base-behind caller (`run` step 0.5) only takes `milestone=none` rows, which the open-PR pass already re-checks every pass, so it is not affected; the Auto-merge decline repeat rule is unrelated.

Docs: `commands/manage.md` Rebases; `commands/manage.md` Mode `babysit`; `docs/guide.md` PR row of the component table

## Scope

- `commands/manage.md` Rebases: after the script's (or the rebase agent's) pushed tips are recorded, when `REPO.md` `babysit` is true, start babysitting on the pushed PRs, once per stack at the lowest pushed child (Mode `babysit` walks up from there), on its recorded head. State this for every caller whose pushed children no babysit walk is already about to cover (the Auto-merge exit 0 caller, the tech-lead update-push caller for children outside the batch, and the rebase-agent path that reports tips). Callers whose walk resumes on the same PR (babysitter FIXED, the Batch gate start at the lowest pushed PR) must not start a second walk on a PR already being walked: the rule says so. A base-behind (standalone) push is unchanged: the open-PR pass re-checks it.
- `commands/manage.md` Mode `babysit` and Batch gate step 4: reconcile the statements of when babysitting starts (they list only the Batch gate push and the FIXED/ESCALATE restart) with the new start. In a pass run with `CODE_FACTORY_DRIVE_PASS=1` the restarted wait is the foreground `checks-evidence.sh` call, as Mode `babysit` states; GREEN merges only through Auto-merge (Head pin: the recorded `headSha` the rebase wrote), never outside it.
- `commands/manage.md` Chore budget bullet (Graph): it already leaves out a PR that qualifies for Auto-merge; make no count change. A rebased PR is now re-checked, so it either merges or stays counted for a stated reason.
- Search over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and the tests for each statement of when babysitting starts or that Rebases launches nothing after exit 0 (examples: `commands/manage.md` Rebases "launch no agent", `docs/guide.md` PR row, `pipelines/standalone.md`); edit each that becomes untrue. No test asserts prompt wording (CLAUDE.md), so none is edited.
- `agents/rebase.md` is out of scope (a sibling ticket changes it).

**Out of scope:** Letting the open-PR pass take milestone rows (a design change to its rule that it never auto-merges a milestone PR); a PR declined `checks-pending` or `checks-failed` that is never rebased (still re-checked only by a later gate or hand-run babysit); the run-pass.py Chore budget count, which is conservative by design; `babysit` false behavior (the owner chose no automatic babysitting).

## Diagrams

Changes an existing control loop: the Rebases step gains a restart.

```mermaid
flowchart LR
  subgraph read
    R1[rebase.sh output lines] --> R2[pushed child sha from old]
  end
  subgraph act
    R2 --> A1{babysit true and child not already in a walk}
    A1 -- yes --> A2[start Mode babysit at lowest pushed child]
    A2 --> A3[checks-evidence on recorded head]
    A3 -- exit 0 GREEN --> A4[Auto-merge with Head pin]
  end
  subgraph record
    R2 --> C1[openPRs headSha recorded before the restart]
    A3 -- GREEN --> C2[run log babysit GREEN at sha]
  end
```

## Acceptance criteria

- [ ] Prose-only fix: scenario "stack PR A with child PR B, `babysit` true, `maxMergeRisk` set; A merges, `rebase.sh` pushes B on `baseBranch` and the manager records B's new `headSha`". Corrected Rebases prose has the manager start babysitting at B on that head, and on GREEN consider B for Auto-merge pinned at that head; the base prose ends after recording and starts nothing. The implementer's report quotes the base prose (`commands/manage.md` at the base SHA) and the changed prose.
- [ ] The same scenario with `babysit` false starts no babysitting, as before.
- [ ] Each Rebases caller states whether it starts babysitting, and no caller starts a second walk on a PR already being walked (the babysitter FIXED path and the Batch gate start).
- [ ] The restarted wait follows Mode `babysit`'s drive-pass rule (foreground `checks-evidence.sh`, never a background command) and merges only through Auto-merge's conditions and Head pin.
- [ ] Every statement of when babysitting starts or what Rebases launches after exit 0 agrees with the new rule across `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`.
- [ ] A reviewer can trace each restart decision (which child, which head, babysit false) to a sentence in Rebases; no test asserts prompt wording.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: this ticket restarts only after a Rebases push. A PR declined `checks-pending`/`checks-failed` that is never rebased is still never re-checked. Should reconcile reconsider `in_review` milestone PRs with green checks (a design change to the open-PR pass's `milestone=none` rule), as a follow-up?
