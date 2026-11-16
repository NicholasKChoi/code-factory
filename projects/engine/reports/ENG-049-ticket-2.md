# ENG-049 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-049-retro-pick-reconciles-open-prs.md
Lint: `ticket-lint.py` exit 0, no errors.

## Summary

ENG-049 "Reconcile and auto-merge open standalone and docs PRs before a terminal retro pick". Bug, component commands, Milestone none, Risk high, about 60 lines of prose (commands/manage.md Mode: `drive`, `next` step 2, Backlog intake, Auto-merge; pipelines/retro.md; doc lines the sweep finds; CHANGELOG). No dependencies. On merge none. Source: GitHub issue #71. It follows the issue's second proposal: a drive pass whose pick is `retro` (either `next` step 2 branch) first runs `run` step 0 reconcile and then Auto-merge over open standalone and docs PRs, then ends on `milestone close` as before. 14 criteria (11 tagged respec 1): the trigger and candidate set, where the evidence comes from, the bounded checks wait, the babysit skip, what happens to a PR that does not qualify, merge reconcile without a rebase, intake order, no re-pick, the interactive path left unchanged, Auto-merge left unchanged (Merging stays gated), the scope agreeing across docs, CHANGELOG, lint, and invariants.

## How each gate gap was folded in

1. **`new milestone` scope**: only `retro` is covered, both branches, which matches the issue (it names only the retro). The "any other terminal pick" wording is gone. `new milestone` sits in Out of scope as a separate follow-up.
2. **Merge path**: the ticket now defines the candidates, which Auto-merge condition reads which evidence (PR body risk, row, ticket, and run logs, the open `needs-you:` rule, the stale-body check point, no stacking, and a `ci-wait.sh` exit 0 on the current head from a logged GREEN or a bounded run in the pass). It skips a PR whose babysit is still in flight in the same session. A PR that does not qualify stays as it is and goes under Needs you. No babysitter launches and no Rebases step runs. Unverified assumptions lists three gh behaviors: `gh pr ready` on an already-ready PR exits 0, merging after the base moved, and `pr checks --watch` reporting on the current head. I have not checked these against gh source at a pinned version.
3. **Trigger**: only rows with `milestone=none` that are `in_review` or `awaiting_merge`. `openPRs` is read only for the recorded head. Milestone rows are never candidates. Reconcile 0.1 to 0.4 still covers every tracked PR, as it does in any `run`. That is bookkeeping and starts no milestone stage.
4. **Table**: the `retro` row must cover both step 2 branches (reworded or a second row), and step 2 points from each branch to the drive rule.
5. **Criteria**: restated as content a reader can check in manage.md and retro.md. Interactive `next` that picks `retro` is explicitly unchanged and out of scope.
- **Grep-sweep note**: the sweep now also covers `docs/` and `README.md`. `pipelines/milestone.md` "delivery and close" and the two `docs/guide.md` retro passages are named as examples to check.

## Diagrams

One Mermaid flowchart of the drive-pass control loop, in read, act, and record phases (trigger, reconcile, each candidate skipped, merged, or listed under Needs you, intake, end on milestone close).

## Open questions

none. The gate's choices were settled by the issue text.

## Overlap

No ticket overlaps. ENG-048 (in_progress) edits the Stale PR body and Final summary sections of manage.md. Auto-merge is already a stale-body check point, so the new pass picks up ENG-048's behavior unchanged. This is adjacent text in the same file, so a rebase may be needed. Neither ticket replaces the other's work. A possible follow-up, not filed: open standalone PRs also stall at the `new milestone` terminal stop when `questionBoard` is false.
