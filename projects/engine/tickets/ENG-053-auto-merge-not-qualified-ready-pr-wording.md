# ENG-053: Auto-merge: a non-qualifying PR keeps its draft state, ready or draft

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 6 (prose in commands/manage.md Auto-merge and Open-PR pass; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "commands/manage.md Auto-merge: 'A PR that does not qualify stays draft' is imprecise for an awaiting_merge row under humanReviewSignal: undraft" (found by the ENG-049 implementer)

## Context

Prompt-only change: the fix is prose in `commands/manage.md`, so no test can read it; a base reading
replaces the regression test (agents/ticket.md, For a bug).

A PR reaches `awaiting_merge` when the human review signal fires (`REPO.md` `humanReviewSignal`:
`undraft`, `approve`, or `label:<name>`; reconcile, `run` step 0 Merges). Under `undraft` the owner has
already marked the PR ready for review, so it is not a draft. Auto-merge is also considered for such a
PR (the open-PR pass candidates are `in_review` and `awaiting_merge` rows).

### Cause

`commands/manage.md`, Auto-merge: "A PR that does not qualify stays draft; list it under Needs you with
the reason." The Open-PR pass, step 5 (Not qualified), says "a candidate that does not qualify stays as
it is (a draft stays draft)". Both assume the PR the factory declines is a draft. For an
`awaiting_merge` PR under `humanReviewSignal: undraft` the PR is ready for review; "stays draft" reads
as if the factory should draft it, or as if the state were wrong. The intended rule is only that the
factory does not change the PR's state when it declines (it never un-drafts or merges one that does not
qualify).

Why the gates missed it: no test exercises manage.md prose, and ENG-049's review checked the new pass
against the qualification conditions, not the draft-state wording of the pre-existing Auto-merge
sentence. Same defect elsewhere: searched `stays draft`, `un-draft`, and `draft` across `commands/`,
`agents/`, `pipelines/`, `references/`; only these two statements say a declined PR is draft.
`agents/babysitter.md` line 21 ("Not open, not a draft, or a ...") concerns the tick's own precondition
for a draft PR and is not part of this defect.

## Scope

- `commands/manage.md`, Auto-merge ("A PR that does not qualify stays draft; list it under Needs you
  with the reason"): state that a PR that does not qualify is left in its current state (a draft stays
  a draft, a PR already ready for review stays ready), and is listed under Needs you with the reason.
- `commands/manage.md`, Open-PR pass step 5 (Not qualified): make "(a draft stays draft)" agree with
  that rule, covering an `awaiting_merge` row whose PR is ready.
- Check other statements of what happens to a declined PR (Batch gate step 5, Mode `babysit`, Final
  summary, Merging-stays-gated wording) and make them agree. Do not change the qualification
  conditions, the merge sequence, or which PRs are candidates.

**Out of scope:** the other BACKLOG Auto-merge items (declined-reason log form, maxMergeRisk-empty
wait, `--match-head-commit`, allow rule), `gh pr ready` behavior on an already-ready PR, scripts, tests.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Auto-merge states that a PR that does not qualify keeps its current state, with a draft staying
  a draft and a PR already ready for review (an `awaiting_merge` row under `humanReviewSignal: undraft`)
  staying ready, and that it is listed under Needs you with the reason.
- [ ] Open-PR pass step 5 states the same rule and does not say a candidate is a draft.
- [ ] No statement in `commands/` says a declined PR is or becomes a draft, and none lets the factory
  un-draft or merge a PR that does not qualify (the conditions and the "never un-draft except under
  Auto-merge" rules are unchanged).
- [ ] Base reading for the implementer's report: for an `awaiting_merge` row with a ready (non-draft)
  PR that fails a qualification condition, quote the base Auto-merge and step 5 text (file and base
  SHA), which says the PR "stays draft", and the changed text, which says it keeps its ready state.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none
