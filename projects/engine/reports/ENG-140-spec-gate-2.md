# ENG-140 spec-gate 2

Verdict: NEEDS_SPEC

Lint: clean (rc 0). Read at origin/eng-128-question-bot-start-unreachable-and-manual.

## Gaps

1. Scope (drive.md, file.md) - the ticket never says how the agent tells a skip from a real start. Both
   exit 0. The script's header says only "0 started, already running, or skipped", and manage.md says "a
   skip line". The line is `skipped: <path>/PROJECT.md sets questionBot: manual, so the owner runs the bot`
   (scripts/question-bot.sh, start branch), but its prefix is documented nowhere. An implementer would
   guess the match (any exit 0? the word "manual"?), and a wrong guess leaves "the bot starts the drive"
   on a manual project, which is the bug. Fix: Scope says "exit 0 with a stdout line starting
   `skipped:` is a skip; any other exit 0 is a start", and that the prefix is the one the ENG-128 tip
   prints. Also state the skip reply's use of the `control.py` stdout: stdout carries the "run from a
   normal shell" fallback. Say whether to show it on a skip (suggest: do not show it, since the owner's
   bot will serve the request, and say the request waits for it).

## Notes

- Criterion 2 ("same replies as before") is fine as a behavior claim. The matching base prose is in drive.md
  lines 38-44 and file.md lines 45-50 at the ENG-128 tip.
- Criterion 3 is a doc-wording search and is allowed. Scope's search also names `agents/` and
  `pipelines/`, but the criterion covers only `commands/`, `docs/`, and the template. Align them. My search
  of `commands agents pipelines references docs templates` at the tip found no other `question-bot.sh start`
  caller. `commands/init.md:170` and `commands/upgrade.md` only name it for permission rules; `allow.sh`'s
  `question-bot.sh start *` pattern already covers the extra argument.
- docs/guide.md: besides the `file`/`drive` paragraph (line ~400) and step 3 (line ~347, "the manager never
  starts it"), `guide.md` line 372 ("`start` from a manager session restarts the service") is unaffected.
- The `Depends on` is correct, the line counts are small, and the diagram, On merge, risk, and Unverified
  assumptions fields are fine. Nothing here needs an owner answer.
