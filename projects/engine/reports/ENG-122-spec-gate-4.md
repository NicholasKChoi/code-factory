# ENG-122 spec gate (report 4)

Verdict: READY

Lint (ticket-lint.py) printed no errors or warnings. Base read at origin/main.

All gaps from report 2 are closed in the re-spec: Risk is high; criteria cover the forced `changed=yes` before the skip branch, the unchanged failure path, the pass cap, and id-matched completion with repeated notifications; the `issue:` line is checked by count only; the notification's nesting is in Unverified assumptions.

Spot checks:
- `commands/manage.md` lines 179-183 hold the quoted "Launch an agent in the foreground when no other agent is running" and "Never end the pass's turn" text.
- `scripts/drive-loop.sh` has `summarize` (line 121), the `changed` computation (line 215), and the `changed == no && forced == yes` skip branch (line 245), so the placement the ticket states exists. `max` is read from `CODE_FACTORY_DRIVE_MAX`.
- `pipelines/standalone.md` (line 33) and `pipelines/docs.md` (line 30) state the same-file exception to the parallel-launch rule, so the invariant "rules agree" is named correctly.
- `tests/acceptance/test_drive_loop.py` has `STUB` with a step table and a pass-cap case, so the new cases fit its style.
- `docs/guide.md` has the drive-loop paragraph (around line 412) that lists the log contents.
- `pipelines/milestone.md` line 86 is the interactive first-run scanner; leaving it is consistent.

Items 1-16: no gap found.

## Notes (non-blocking)
- Scope's "stays unless it can run in a drive pass" for the milestone scanner is slightly hedged. The first-run flow is interactive, so the implementer should leave it and say so.
- The implementer must confirm the stream shape against a real `drive-<key>.out` and record it, as the ticket states.
