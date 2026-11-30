# ENG-186 spec-gate report 13

Ticket-lint (graph and spec at origin/main) exits 0 with warnings only. The sibling-overlap warnings (ENG-180, 183, 184, 185, 193, 195, 198 on `commands/manage.md` and `docs/guide.md`) are edits to different paragraphs; they can run in parallel and merge-conflict handling is rebase's job. The review-only warning on criterion 3 is on `pipelines/debug.md` prose, which no test can run, so a reviewer-confirmed form is allowed.

Respec 3 checks:
- Deny set: `ticket` is dropped, with the rule that every denial leaves resumable state. The rule is stated in Scope and consistent with criteria 1, 2, and the docs criterion.
- The `pipelines/debug.md` CONFIRMED step at origin/main (lines 28-35) puts spec-gate before the branch deletion and the RCA `Ticket` write, as the ticket says. The reorder is grounded and the ticket scopes it as prose.
- `pass-context.sh` at origin/main takes `check <unit>`, prints `over <tokens> <cap>`, and exits 3, as Scope relies on.
- Risk standard: no `criticalPaths` entry or strong-model trigger applies. Item 16 does not apply.
- Prior respec 1 and 2 items (driver args, the one allowed test edit) are unchanged and were verified in report 7.

## Notes

- ENG-187 still needs its own re-spec for the driver args.
- Matching the older `Task` tool name in the hook matcher is cheap but not required.

## Verdict
verdict: READY
