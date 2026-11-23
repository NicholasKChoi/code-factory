# ENG-155 spec-gate 4

Ticket: tickets/ENG-155-manage-driver-handoff-and-guide.md (risk high, re-spec 2). Base origin/main. ticket-lint (--graph, --spec): exit 0, no errors or warnings. Siblings read: ENG-151, 152, 153, 154 ticket files.

## Verdict: READY

Gate 3's two gaps are closed.

1. `done` timing per kind: Scope 3 now says `return`/`error` retire after the state change and before any launch, and `state`/`ci`/`auto-merge` retire first. It gives the reason a lost line is safe: the row is `in_review` with its `openPRs` entry, so the open-PR babysit and Auto-merge passes still find it, and Auto-merge's own preconditions (PR open, head equal to `openPRs.<n>.headSha`, checks evidence) run before any merge. Idempotence is test-pinned (rerun-safety criterion), and the prose order is a criterion.
2. Mode `drive` intro: Scope 7 and its criterion now name it. Verified at origin/main manage.md line 1066-1067 ("`drive-loop.sh` runs each pass that way"), and the Fresh-session loop at 1197.

Checked and consistent: the line grammar and per-kind rules match ENG-152 Scope 13; `allow.sh` today lists ticket-lint, control, and drive-cost, so the new rule goes in the base group, and ENG-151 and ENG-154 add their own rules (the ticket's "every no-flag script" rule covers them); ENG-154 owns `stateVersion` 11, so no bump here.

## Notes (non-blocking)

- ENG-152 says the `ci` line means "the manager launches the babysitter", while this ticket routes it through Mode `babysit` (foreground CI wait, then babysitter). The driver already waited, so the manager repeats the wait unless the word is non-green. State in the manage.md text that a non-green `ci-wait.sh` word skips the repeat wait and goes straight to the babysitter.
- The batch-level `return` rule (skip rows already `in_review`) has no writer among the siblings (ENG-153 hands multi-row batches off as `state` lines). It is a harmless superset; say it applies if a driver writes such a line.
- Say in the `driver-handoff.py` header that `done` removes every line with the key, including a reused-key line `list` reports as malformed. Pick and test a blank-only file under `list` (exit 0 with no output, or exit 1).
- Prose-only part of the high-risk hotspot: the order of `done` against the state change and launch in manage.md has no test (only the idempotence of the script does). tech-lead should list it under Review focus. The merge itself is guarded by Auto-merge's existing preconditions.
