# ENG-194 spec-gate (round 4)

Checked at origin/main. Lint with --graph and --spec: exit 0, one warning (review-only on criterion 7).

## Notes

- Both round-2 gaps are closed: the Tests line states the rule only, and criterion 3 names the integrated, superseded and discarded cases plus the open-status control.
- The review-only warning on criterion 7 is acceptable: `agents/ticket.md` and `commands/manage.md` are prompt text no test can run, and the script half is covered by criteria 1-6.
- Grounding checked: `DONE`, `read_graph` and `scope_paths` exist in `scripts/ticket-lint.py`. The Rework lint (`commands/manage.md` ~815) and the post-re-spec lint (~875) both omit `--graph`. The sibling Depends-on sentence is at `agents/ticket.md` lines 22-23, and no other file states it.
- Not blocking, and the implementer picks one: in directory mode an overlapping pair may be warned from both sides, so a test should not pin a count. The behavior for a linted ticket whose own graph row is missing or done is unstated. Reachability should tolerate cycles and a Depends-on id with no ticket file.

## Verdict

verdict: READY
