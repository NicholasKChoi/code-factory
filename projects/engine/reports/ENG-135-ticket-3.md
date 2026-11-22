# ENG-135 ticket author, re-spec 1 (report 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-135-loop-start-discovery-drained.md
Base read: origin/main 31547f6 (ENG-131 integrated). ENG-133 read from its ticket file as it stands (needs_spec, being re-specced).

## Summary

"Run discovery at drive-loop start and start no session on a drained pick", component scripts, risk high,
about 150 business LOC, Depends on ENG-131 (integrated) and ENG-133. Folds in spec-gate report 2:

- Gap 1, first proposed fix (design the exception out): Scope item 3 removes the "a discovery scanner
  group" checkpoint from manage.md Files and the `discovery` unit from `scripts/pass-context.sh`
  (`check discovery` then exits 2). The discover-session cap exception, the discovery `cap:` line, and
  the marker read after the discover session are gone; the peak `issue: discovery passed the context
  cap` line and the extras line stay. The Run log and Terminal conditions statements of the cap rule
  then hold with no exception and are not edited. Test backing: a test_pass_context case that
  `discovery` is rejected, plus the existing `PromptCallTest`, which fails if a prompt still calls
  `check discovery`. This departs from design/M3.md (the checkpoint "where" row and C2's
  `cap: discovery` form), so it is an `owner` open question; the design was not edited.
- Gap 2: new criteria for the flock window (the discover stub cannot take the flock, the pass-1 stub
  can, free after the loop), the discover call's env (`DRIVE_PASS=1`, same `CODE_FACTORY_LOCK_OWNER`
  as the pass), and the manager lock free after the ok-discovery, `noplugin`, and busy-flock paths.
- Gap 3: "No owner answer is lost" named as adjacent in Invariants.
- Notes: Scope re-grounded at 31547f6, overlap list refreshed (ENG-131/123/132 dropped as integrated,
  ENG-134 and ENG-136 added); the descriptor is closed at the `run_claude` call site with a
  redirection, so ENG-133's `run_claude` is not edited; `flock -E` left to the implementer as an
  example; the `noplugin` criterion now forbids a `stopped at the` pass-cap line.

Criteria tagged `(respec 1)`; `## Re-spec 1 - 2026-11-22` appended.

## Diagrams

One Mermaid flowchart (read / act / record / passes) of loop start; the exit-3 node was removed and
the flock-closed-for-the-call and no-`cap:` notes added.

## Open questions

- owner: confirm dropping the discovery scanner group checkpoint and the `cap: discovery` log form
  (design/M3.md "manager cap checkpoint | where" row and C2), so the design rows are updated; or keep
  the checkpoint, and the ticket instead adds a tested `discovery.sh record` refusal and edits the
  Files, Run log, and Terminal conditions statements.

## Overlap

- ENG-133 (needs_spec, re-spec in parallel): its Out of scope names "its `cap:` ... lines with
  `discovery` in place of `pass <n>`" as this ticket's; after this re-spec there is no discovery
  `cap:` line. The ENG-133 re-spec can drop that clause. ENG-133's stub's end-to-end check already
  uses `check gate`, so removing the `discovery` unit does not affect it.
- ENG-136 depends on this ticket; ENG-134 parses the `discovery:` line, unchanged.

## Lint

`ticket-lint.py --graph --spec origin/main`: no errors; one warning stands:
`open-question: Open questions is not none; confirm none decides main-path behavior`. It does decide
main-path behavior (whether the checkpoint goes); it is marked `owner` as the manager instructed.
