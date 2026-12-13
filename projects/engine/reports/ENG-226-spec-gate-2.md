# ENG-226 spec gate (round 2)

Read at `origin/main`. ENG-225 and ENG-223 were judged from their ticket files, since neither is integrated.
ticket-lint reported no errors. Its warnings:
- Five sibling-overlap warnings, all on `docs/guide.md` (a hubFile) or `README.md` and `scripts/drive-end.py`. The ticket only reads or lists these, so no overlap is real. The `README.md` entry is named in Scope only as a place the search found nothing, so drop it from Scope or say so in the docs line.
- One review-only warning on the `docs/guide.md` criterion. That is text no test can run, so a reviewer may confirm it.

Checked clean: grounded scope (`request_loop`, `start_up`, `write_alive`, `STATE_DIR`, `DRIVE`, `LOCK`, `TEXT_MAX`, `DiscordTransport.ask`'s `allowed_mentions`, `FakeTransport`, and `tests/acceptance/test_take_request.py` all exist as described); contracts against ENG-225 (`summarize`, `End` fields, `DriveEndError`); the guide and doc sites; risk `high` (the `bot/**` "No owner answer is lost" invariant, and `request_loop` control flow changes); size; On merge; unverified assumptions; no rule exceptions added.

## Notes

- The notice's pause line: `pauses` can grow while `cls` is not `pause` (a drive that already resumed). Say which line the "paused until" text comes from then (the log's last `paused until` line, read by the sweep).
- "Older open handoff": say it means open items with `kind: handoff` that are not in `new`. The ticket never names the field.
- Step 1 for a log that is not recorded and whose `summarize` fails: say it is left unrecorded and retried. Criterion 4 only speaks of "its record is unchanged".
- Criterion 2's `interrupted` case needs a log that is after the bot's start time and also over 120 s old. Say the test passes an old start time through the new `request_loop` parameter.
- The `README.md` entry in the Docs line is a no-op. See the lint note above.

## Spec gaps

- Acceptance criteria (item 16, hotspots) - Scope states three behaviors that no criterion tests: (a) the in-memory record keeps the new state when the file write fails, and the failure is logged once per change, so an unwritable state dir never reposts every sweep; (b) a log recorded `interrupted` that later gets an `ended` line posts nothing more; (c) a served project whose `reports/` directory is unreadable keeps its record entries. These are the repost-loop, double-post, and lost-record hotspots on a `high` ticket, and an implementer could skip any of them with all listed criteria still green. Fix: add three criteria. (a) A test makes the record write fail (an unwritable `STATE_DIR`), runs several sweeps, and asserts exactly one post and one logged failure. (b) A test posts for a log that ends `interrupted`, appends an `ended` line, sweeps again, and asserts no second post. (c) A test makes one project's `reports/` unreadable and asserts its entries stay while another project's deleted-log entry is dropped. [mechanical]
- Scope, notice text (header cap) - "a header that already holds the cap never loses the header" contradicts "at most `TEXT_MAX` characters": a long `reason` or project title can put the header alone over the cap, and the criterion tests only list overflow. An implementer must guess between exceeding the cap (Discord rejects it, so the notice is lost) and cutting the header. Proposed fix: say the reason is cut with `…` so the header and cost line fit under the cap, and add a criterion with a reason longer than `TEXT_MAX` asserting the length is at most `TEXT_MAX`, the project title and the owner mention remain, and the post succeeds.
- Scope, wiring - `start_board` is a nested function in `main()` that returns nothing, and `StartupTest`'s stub also returns `None`. "Builds the mapping from the transports `start_board` creates" does not say how `start_up` gets each transport (a return value, or reading it from `router.syncs`), what key the mapping uses (the `served_projects()` unresolved dir, or the board path), or how the `start_up` unit test supplies transports. The criterion "a transport for each served project" cannot be asserted without this. Proposed fix: state that `start_board` returns its `DiscordTransport`, that `start_up` keys the mapping by the `served_projects(boards)` entry, and that the call-shape test's stub returns a transport per board.
- Scope, `drive_end_sweep` contract - the signature is `(project, transport)`, but the sweep needs the bot's start time and the record. It also needs a board for the notice items: the served `<project>/QUESTIONS.md`, or the mark's path (`summarize` reads the mark's path by default). Notice item text and `thread` come from that board, so which one is a behavior choice. Proposed fix: list the parameters (start time, record holder) and state that the notice reads the served project's board, and that `new` ids missing from it are skipped.
- Decisions (item 8) - the ticket says an `interrupted` post followed by a slow `ended` write posts nothing more. `design/M5.md` Behavior rules, sweep row, says "`ended` posts again only if `notify` and the class says so; accepted". The ticket silently picks the stricter rule. Proposed fix: either follow the design row, or add the design doc to Scope and edit that row so the two agree. The new row would state that a log recorded `ended: true` is never posted again.

## Verdict
verdict: NEEDS_SPEC
gaps: 5 owner=0 mechanical=1
