# ENG-226: The bot posts a drive's end to the owner on Discord

- **Type**: Feature
- **Component**: bot
- **Milestone**: M5
- **Priority**: medium
- **Risk**: high
- **Invariants**: Merging stays gated (the bot loads `scripts/drive-end.py` by path and calls no `gh`); No owner answer is lost (`bot/**`: the new sweep step runs inside `request_loop`, and a failure in it must never stop request taking, the heartbeat, or board sync, which carry the answers)
- **Unverified assumptions**: a discord.py text channel's `guild.id` is the id in `https://discord.com/channels/<guild id>/<thread id>`, and that URL opens the thread on a phone; `channel.send(content, allowed_mentions=AllowedMentions(everyone=False, roles=False, users=[Object(id=owner)]))` pings only the owner and works in the channel that holds the board threads; a channel message of up to `TEXT_MAX` characters is accepted (the tests use a stand-in `discord` module and `FakeTransport`; no Discord call is made)
- **LOC estimate**: 250 (`bot/run.py` sweep, notice record holder, notice text, `request_loop` and `start_up` wiring about 190; `bot/discord_transport.py` `post_message` and thread URL helper about 30; `bot/fake.py` about 15; docs excluded)
- **Depends on**: ENG-225, ENG-223
- **On merge**: none
- **Source**: M5 criterion M5.1; the M5 design (Notice record and message; Behavior rules, sweep and notice rows); `plans/M5.md` outline E and Design questions 6, 7, 8

## Context

The bot reaches the owner only through board-item threads, so a drive that stops, pauses, or leaves answers waiting is invisible on a phone. This ticket adds one sweep step to `request_loop` that classifies each served project's drive logs with `summarize()` from `scripts/drive-end.py` (ENG-225) and posts one channel message that @-mentions the owner when the owner is needed. The step lives in the bot's core sweep, which also carries the heartbeat and drive-request taking, so it must fail alone.

## Scope

Contract names from ENG-225 (not yet integrated): `summarize(log, board=None) -> End`, loaded by path (`scripts/drive-end.py`, hyphenated name; `importlib.util.spec_from_file_location`, path built from `bot/run.py`'s own location as `DRIVE` and `LOCK` are); `End` fields `end` (`ended`/`interrupted`/`running`), `cls`, `reason`, `passes`, `cost`, `new` (list of `"Q<n>"`), `notify` (bool), `pauses`; `DriveEndError` (raised for an unreadable log or named board, and for a failed `lock.sh` call).

### `bot/run.py`

- `drive_end_sweep(project, board, transport, started, record)` (respec 1): one sweep step for one served project. `project` is the `served_projects(boards)` entry; `board` is the first path in `boards` whose directory is `project` (the board that project's `start_board` served); `transport` is that board's transport; `started` is the bot's start time (epoch seconds); `record` is the notice record holder below. It lists `<project>/reports/drive-*.md` in name order and, as the M5 design "Notice record and message" states:
  1. A log not in the record whose mtime is not after `started` is added with the state it holds now (`ended`: its `summarize` end is `ended`; `interrupted`: its end is `interrupted`; `pauses`: its count) and posts nothing. A log whose mtime is after `started` is swept by rule 2 from a baseline of `ended: false, interrupted: false, pauses: 0`, so a drive that began and ended after the bot started still posts. When `summarize` fails for a log not in the record, the log stays out of the record and is retried on the next sweep under the same rule (respec 1).
  2. For each recorded log whose `ended` is false, call `summarize(log, board)` (in a worker thread, so its lock-status call never stalls the event loop). Post when `notify` is true and one of these holds against the record: the end is `ended` and the record's `ended` is false; the end is `interrupted` and the record's `interrupted` is false; `pauses` grew. Then record the new state (`ended` and `interrupted` each true exactly when the end is that value, and `pauses`). Because `notify` is false for `running` with any class but `pause`, a `running` log whose class is not `pause` posts nothing even when `pauses` grew; its new `pauses` is still recorded (respec 2). A log recorded `ended: true` is never summarized or posted again. A log posted as `interrupted` that later gets its `ended` line (a slow write, not a crash) posts once more only when `notify` is true for that end, as the design's sweep row accepts; repeated sweeps of a log that stays `interrupted` post nothing more (respec 1).
  3. Drop record entries for logs that no longer exist, for this project's `reports/` directory only. When the directory cannot be listed, the sweep for that project changes no entry (respec 1).
- `summarize` is called with the served `board`, so `new` and the notice's items come from the board the transport's threads belong to. The notice reads that board with `bot/board.py` `parse`; a `new` id the read does not find (deleted between the two reads) is skipped (respec 1).
- Failure rules (design Behavior rules): a `DriveEndError` or any exception from `summarize` for one log is logged and leaves that log's record unchanged, so the next sweep retries it, and the other logs of the sweep still run; a failing `post_message` leaves the record unchanged for that log, so the next sweep retries, and at most one post is made per change once a post succeeds; the record is updated only after the post succeeds (a crash between post and write may repeat a notice, never lose one).
- Notice record holder (respec 1): a small object `drive_end_sweep` takes, which owns the in-memory record and its file. The file is `drive-notices.json` in the per-user `STATE_DIR` (`${XDG_STATE_HOME:-$HOME/.local/state}/code-factory`, never TMPDIR), shape `{"<absolute drive log path>": {"ended": bool, "interrupted": bool, "pauses": n}}` (the design's two fields plus `interrupted`, which the design's slow-`ended` row needs; nothing but the bot reads the file). It is loaded once when the holder is built: a missing or unparseable file is an empty record (logged when unparseable), so a restart then records every old log silently under rule 1. Each change is written atomically (temp file in the same directory, then `os.replace`, as `write_alive` does). The in-memory record keeps the new state when the write fails, so a failing write is logged once per change and never reposts every sweep. No migration: the bot creates the file on first use.
- Wiring (respec 1): `start_board` in `main()` returns the `DiscordTransport` it builds. `start_up` records `time.time()` once, collects each board's returned transport, builds a mapping keyed by the `served_projects(boards)` entry (the unresolved project dir; the first board of a project dir supplies its transport), builds the notice record holder, and passes the mapping, the start time, and the holder to `request_loop` as new optional parameters. `request_loop` finds each project's board as `drive_end_sweep` describes. After `take_request` in each project's iteration, the sweep step runs under its own `try`/`except Exception` that logs and moves on, so neither a failing sweep nor a project without a transport stops request taking, the heartbeat, or the next project. Called without the new parameters, `request_loop` runs no sweep and behaves as at the base.
- Notice text, built by a function the sweep calls, written for a phone and at most `TEXT_MAX` characters including the owner mention:
  - a first line naming the project title and what happened (drive stopped for `stop` and `cap`, interrupted, ended, or paused), then the reason; a second line with the pass count and cost (cost omitted when `-`). When the end turned `ended` or `interrupted`, the line names the end, not a pause. A pause post (only `pauses` grew, end `running`, class `pause`) says it paused until the time on the log's last `paused until` line, as a usage limit; that text is the `End`'s `reason`, which ENG-225 takes from the last `paused until` line while the class is `pause` (pass lines after the pause keep the class `pause`), so the sweep does not re-read the log (respec 2);
  - a `Waiting on you:` list of the `new` items, open ones first and answered ones after with `(answered)`, then every open board item with `kind: handoff` that is not in `new`; each as its id, question, and thread URL; an item with no `thread` field is listed without a URL; the section is left out when nothing qualifies (respec 1);
  - the project title is the board heading `# <title>: Questions`, else the project folder name (the thread label);
  - when the list does not fit under the cap, list items until the cap and end with `…and <k> more`, where `k` is the number of items left out;
  - when the first two lines alone exceed the cap (a long reason or title), the reason is shortened and ends with `…`, then the title if still needed, so the text fits; the owner mention is never cut (respec 1).
- Update the module docstring (it lists what the bot does each `REQUEST_CHECK`) and the `request_loop` and `start_up` docstrings.

### `bot/discord_transport.py`

- `DiscordTransport.post_message(text)`: sends one message to the channel the board's threads live in, prefixed with the owner mention, with `allowed_mentions` limited to the owner exactly as `ask` does. A helper returns the thread URL `https://discord.com/channels/<guild id>/<thread id>` with the guild id taken from the channel. Neither touches `render()` (ENG-223 changes it; this ticket adds methods only, hence the dependency). Update the module docstring's one-thread-per-item statement to cover the channel notice.

### `bot/fake.py`

- `FakeTransport.post_message(text)` records the text (as `replies` and `closed` are recorded) and prints it through `out`; its thread URL helper returns a deterministic URL a test can assert. Update the file header's list of printed actions.

### Docs and comments the change makes untrue

Found by search over `bot/`, `docs/`, `scripts/`, the command prompts, and the tests: `bot/run.py` module, `request_loop`, and `start_up` docstrings; `bot/discord_transport.py` module docstring ("one thread per board item in one channel"); `docs/guide.md` module table rows for `run.py` ("starts drive loops, and keeps the `bot.alive` heartbeat") and `discord_transport.py` ("one thread per board item"), and the "Answering questions from Discord" section, which says nothing of a channel notice (add a short paragraph stating when the bot posts and when it stays silent, in rules not measured results); `bot/fake.py` header. Existing tests that depend on the changed call: every test that pins how `start_up` calls `request_loop` or what `start_board` returns gets the new expected arguments, and its `start_board` stub returns a transport per board (example: `bot/tests/test_discord.py` `StartupTest`, whose `request_loop` stub takes `(boards, booted)`); a test that calls `request_loop` without the new parameters keeps its assertions (examples: `RequestLoopTest`, `tests/acceptance/test_take_request.py` `DRIVER`).

### Design follow-up (respec 2)

The M5 design (the project's design file for M5, a factory file outside the code repo) is updated to match this ticket, by the manager before the ticket starts: the Contracts row for `bot/run.py` names `drive_end_sweep(project, board, transport, started, record)`; "Notice record and message" and the per-user state example give the record shape `{"ended", "interrupted", "pauses"}`; and the sweep step 1 rule states the start-time baseline of rule 1 above. The implementer and review check contracts against the updated design.

**Out of scope:** the drive-end script and the `board:` mark (ENG-225); `render()` and `links=` (ENG-223); the footer; `/stop` or any slash command; posting a drive's end as a board item; `control.py status`; migrations.

## Diagrams

```mermaid
flowchart TD
  subgraph read
    L[reports/drive-*.md] --> S[summarize log, served board, in a worker thread]
    B[served QUESTIONS.md] --> S
    R[notice record: ended, interrupted, pauses] --> D{notify, and end turned ended, or turned interrupted, or pauses grew?}
    S --> D
  end
  subgraph act
    D -->|yes| P[post_message to channel, owner mentioned]
  end
  subgraph record
    P -->|ok| W[update in-memory record, write file atomically]
    W -->|write fails| X[log once, keep in-memory state]
    P -->|fails| K[record unchanged, retry next sweep]
    D -->|no| W
    S -->|DriveEndError or any exception| K
  end
```

## Acceptance criteria

All sweep cases below run through the bot in a subprocess with a stand-in `discord` module and a fake transport, against fixture drive logs, as `tests/acceptance/test_take_request.py` does, so they run without discord.py; every case fails at the base, where no sweep exists.

- [ ] On the first sweep after a bot start, a project holding finished logs (`ended` with `stop`, `cap`, and a silent drain with new items) posts nothing and records each log; a second bot run over the same logs also posts nothing. A test fails if a restart posts an old end.
- [ ] (respec 1) A log written after the bot's start time that ends with `stop` and, separately, one that ends `interrupted`, each post exactly once and not again on later sweeps; a log that ends `yield` with new items posts nothing; a silent drain with new items posts; a `running` log with no pause posts nothing. The `interrupted` case needs a log older than 120 s that is still after the start time, so its test passes an earlier start time through `request_loop`'s new start-time parameter. A test fails if any of these posts twice or the wrong ones post.
- [ ] (respec 2) A running log that gains a `paused until` line posts once; a second `paused until` line posts again; sweeps between them post nothing; the pause message says it paused until the time on the log's last `paused until` line. A log that gets a `paused until` line and then a pass line before the next sweep posts once, with that pause's time. A `running` log whose class is not `pause` posts nothing even when its `paused until` count grew. A test fails if only the first pause posts, if each sweep reposts, if the time comes from an earlier pause line, or if a non-`pause` running log posts.
- [ ] (respec 1) A log posted as `interrupted` that then gets its `ended` line posts once more when the ended class notifies (`stop`) and posts nothing when it does not (`yield`, or a drain with no new items); across several sweeps while it stays `interrupted` it posts once. A test fails if the `ended` line is never posted, or if a non-notifying end or a still-interrupted log reposts.
- [ ] (respec 1) When `summarize` fails for one log (a `DriveEndError`, and separately any other exception) nothing is posted for it and its record is unchanged, and a log not yet in the record stays out of it; on a later sweep where it succeeds, it posts once; another project's log in the same sweep still posts. A test fails if the failure ends the sweep, loses the notice, or marks the log seen.
- [ ] When `post_message` raises, the record for that log is unchanged and the next sweep posts it once; when it succeeds the log is not posted again. A test fails if the record is updated before a successful post.
- [ ] (respec 1) When every write of the record file fails, a log that ends after the start time is posted exactly once across several sweeps and the write failure is logged once for that change, not once per sweep. A test fails if a failed write reposts or if the failure is logged every sweep.
- [ ] (respec 1) A recorded log whose file is deleted loses its record entry and posts nothing; entries of another project's logs stay. When one project's `reports/` directory cannot be listed, that project's entries stay while another project's deleted-log entry is dropped in the same sweep. A test fails if an unlistable directory drops its entries.
- [ ] Two projects whose logs end in the same sweep produce one post each, each naming its own project title (board heading, and the folder name when the board has no heading).
- [ ] (respec 1) The notice lists `new` items with their thread URLs built from the transport's helper, open before answered, an open `kind: handoff` item that is not in `new` once, a handoff that is also in `new` once and never twice, a `new` id missing from the board skipped, an item without `thread` with no URL, and no `Waiting on you:` section when nothing qualifies. When items exceed the cap the text is at most `TEXT_MAX` characters, keeps its header, and ends with `…and <k> more` where `k` is the number left out; a test with enough items to overflow asserts `k` equals the count not listed.
- [ ] (respec 1) A drive whose `reason` is longer than `TEXT_MAX` posts a text of at most `TEXT_MAX` characters that still holds the owner mention and the project title, and the post is recorded by the fake transport. A test fails if the text exceeds the cap or if the mention or title is cut.
- [ ] The record file lands under `$XDG_STATE_HOME/code-factory` (else `$HOME/.local/state/code-factory`) whatever `TMPDIR` is: a test runs two bot processes with different `TMPDIR` and the second sees the first's record and posts nothing for a finished log. A test fails if the file moves under `TMPDIR`. An unparseable record file is treated as empty and does not crash the bot; the record file is never left partly written (a test interrupts the write between temp file and replace and reads the old content).
- [ ] A sweep step that raises, and a project with no transport, do not stop `take_request` for that or the next project, nor the heartbeat rewrite: a drive request filed for a later project is still taken in the same sweep. A test fails if the sweep step is outside its own `try`.
- [ ] While `summarize` blocks (a test patches it to wait on a thread event), a concurrently running coroutine on the same loop keeps progressing; a test fails if `summarize` runs on the event loop thread.
- [ ] (respec 2) `start_up` passes `request_loop` a mapping keyed by each served project dir (unresolved, as `served_projects` returns it) whose value is the transport `start_board` returned for that project's first board, a start time taken once at startup, and the notice record holder; a test with two boards whose `start_board` stub returns a distinct transport per board asserts the mapping. `request_loop` called with only its previous arguments runs no sweep and behaves as before (every test that pins the old call keeps its assertions except the `start_up` call-shape tests).
- [ ] `DiscordTransport.post_message` sends to the board channel with the owner mention and `allowed_mentions` naming only the owner (no `everyone`, no roles); the thread URL helper returns `https://discord.com/channels/<guild id>/<thread id>` for the channel's guild. A test with the stand-in discord objects asserts the send arguments; it fails if `allowed_mentions` is omitted or lists anyone else. `FakeTransport` records `post_message` text.
- [ ] (respec 2) The `docs/guide.md` module-table rows for `run.py` and `discord_transport.py` name the drive-end sweep and the channel notice instead of describing only the heartbeat and drive loops and one thread per board item, and the "Answering questions from Discord" section states when the channel notice is posted and when it is not (review reads it).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-13

- Underspecified: the record-write failure, unlistable `reports/`, and slow-`ended` paths had no criterion; the header could exceed the cap; `start_up` had no stated way to get each transport; `drive_end_sweep` lacked its start time, record, and board; the slow-`ended` rule contradicted the design's sweep row.
- Changed: followed the design row (an `ended` after an `interrupted` post posts again when `notify`), which needs an `interrupted` field in the record; `start_board` returns its transport and the mapping keys on the `served_projects` entry; the sweep takes `(project, board, transport, started, record)` and reads the served board; the header's reason, then title, is cut with `…`; the pause time comes from the log's last `paused until` line; added criteria for each.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-12-13

- Underspecified: the pause criterion assumed a pass after a pause changes the class, which ENG-225's rule contradicts (a pass after a pause keeps class `pause` while `running`), and the ticket changed the design's `drive_end_sweep` signature and record shape without saying the design moves with it.
- Changed: the pause time is the `End`'s `reason` (last `paused until` line); a `running` log of another class posts nothing even when `pauses` grew; added the pause-then-pass case; Scope names the `design/M5.md` edits; the guide criterion names the rows Scope lists; the start-up criterion drops the list wording.
- No branch work exists yet; nothing to keep or discard.
