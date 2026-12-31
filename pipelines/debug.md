# Pipeline: debug

A bug whose cause is unknown, typically one that shows only in a deployed environment. It ends when
the cause is confirmed, by handing the bug to the standalone pipeline as a ticket, or at escalation.
The loop's state is `$PROJECT_DIR/reports/<id>-rca.md` (template
`${CLAUDE_PLUGIN_ROOT}/templates/RCA.md`); with `questionBoard` true each owner step waits on the
board, and with `driveOnAnswer` the answer starts the next pass.

Intake: `(debug)` items in `$FACTORY_DIR/BACKLOG.md`, or `manage debug <bug>`, where `<bug>` is a
BACKLOG.md entry, a description with what the owner saw, or the id of an open RCA. A bug whose cause
is unknown, above all one seen only in a deployed environment, comes here before any ticket.

| stage | agents | owner questions | drive |
|-------|--------|-----------------|-------|
| open | | | runs |
| pass | debugger | `repro` items | runs |
| confirmed | ticket | | runs: the standalone pipeline takes over |
| escalated | | under Needs you | ends the drive (human-stop) |

`next` picks `debug <id>` when an RCA has Status `investigating`, or `waiting` on board items now
answered, and otherwise `debug <item>` for the first `(debug)` item.

1. **Open**: for a new bug, take the next ticket id (the fix ticket reuses it) and remove its
   BACKLOG.md entry once the RCA holds the symptom and evidence.
2. **Pass**: launch `code-factory:debugger` (Opus) with the id, the RCA path, the symptom and evidence
   for a new bug, and every `repro` answer since the last pass with its `Attached:` paths. Delete
   each answered item once passed (manage.md Question board). Route the verdict:
   - **CONFIRMED**: launch `code-factory:ticket` (Type Bug, Milestone `none`, Source the RCA path),
     then file its report's `## Proposed docs item` as `pipelines/standalone.md` `## ticket` says
     and add the standalone row (`graph.py add ... milestone=none criteria=none status=draft`).
     Before the spec-gate launch, delete the diagnostic branch (`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/push.py" --project "$PROJECT_DIR" <debug/<id> task checkout path> --delete debug/<id>`, then
     `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.py remove "$PROJECT_DIR" debug/<id>`, which removes
     its task checkout and with it the local branch; its preview goes with it) and write the ticket
     path into the RCA's `Ticket` line. A failed remove is deferred cleanup (manage.md Checkouts), and so
     is a refused remote delete (a cloud session may not delete branches): note the branch and go on.
     Log `debug: <id> confirmed -> <ticket>`, then spec-gate as usual.
   - **NEXT**: run another pass.
   - **WAITING**: file the drafted question (`$B add ... kind=repro blocks=<id>`, passing its drafted `links=`; the Filing retry without `links=` applies), write its `Q<n>`
     into the RCA Status (`waiting Q<n>`), and end the mode; in `drive` the pass drains on it.
     Without the board, ask it in chat and stop.
   - **ESCALATE**: set Status `escalated` and put the RCA under Needs you.
3. **Caps**: 6 debugger passes and 3 `repro` round trips per bug, counted in the RCA header. At
   either cap, set Status `escalated` and put the RCA, what it rules out, and the top hypothesis
   under Needs you.
4. Commit the state after every pass.

Agents never sign in anywhere. A step that needs credentials, production, or the owner's device is a
`repro` item. Anything that would change production (promote, redeploy, a production env var or
data) is a `confirmation` item the owner approves and runs; the debugger never does it.

`debug/<id>` branches belong to this pipeline. Each lives in a task checkout at
`$FACTORY_DIR/<worktreeRoot>/debug/<id>`, which `checkout.py clean` keeps (`debug branch`); only the
Confirmed step above removes it. Never stack on the branch, and never let tech-lead or babysit act
on it.
