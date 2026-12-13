# ENG-226: The bot posts a drive's end to the owner on Discord

- **Type**: Feature
- **Component**: bot
- **Milestone**: M5
- **Priority**: medium
- **Risk**: high
- **Invariants**: Merging stays gated (the bot loads `scripts/drive-end.py` by path and calls no `gh`); No owner answer is lost (`bot/**`: the new sweep step runs inside `request_loop`, and a failure in it must never stop request taking, the heartbeat, or board sync, which carry the answers)
- **Unverified assumptions**: a discord.py text channel's `guild.id` is the id in `https://discord.com/channels/<guild id>/<thread id>`, and that URL opens the thread on a phone; `channel.send(content, allowed_mentions=AllowedMentions(everyone=False, roles=False, users=[Object(id=owner)]))` pings only the owner and works in the channel that holds the board threads; a channel message of up to `TEXT_MAX` characters is accepted (the tests use a stand-in `discord` module and `FakeTransport`; no Discord call is made)
- **LOC estimate**: 230 (`bot/run.py` sweep, notice record, notice text, `request_loop` and `start_up` wiring about 170; `bot/discord_transport.py` `post_message` and thread URL helper about 30; `bot/fake.py` about 15; docs excluded)
- **Depends on**: ENG-225, ENG-223
- **On merge**: none
- **Source**: M5 criterion M5.1; the M5 design (Notice record and message; Behavior rules, sweep and notice rows); `plans/M5.md` outline E and Design questions 6, 7, 8

## Context

The bot reaches the owner only through board-item threads, so a drive that stops, pauses, or leaves answers waiting is invisible on a phone. This ticket adds one sweep step to `request_loop` that classifies each served project's drive logs with `summarize()` from `scripts/drive-end.py` (ENG-225) and posts one channel message that @-mentions the owner when the owner is needed. The step lives in the bot's core sweep, which also carries the heartbeat and drive-request taking, so it must fail alone.

## Scope

Contract names from ENG-225 (not yet integrated): `summarize(log, board=None) -> End`, loaded by path (`scripts/drive-end.py`, hyphenated name; `importlib.util.spec_from_file_location`, path built from `bot/run.py`'s own location as `DRIVE` and `LOCK` are); `End` fields `end` (`ended`/`interrupted`/`running`), `cls`, `reason`, `passes`, `cost`, `new` (list of `"Q<n>"`), `notify` (bool), `pauses`; `DriveEndError`. A missing board gives an empty `new`, not an error.

### `bot/run.py`

- `drive_end_sweep(project, transport)`: one sweep step for one served project (`<project>/reports/drive-*.md`, name order), as the M5 design "Notice record and message" states:
  1. A log not in the record is added with the state it holds now (`ended`: its `summarize` end is `ended` or `interrupted`; `pauses`: its count) and posts nothing when its mtime is not after the bot's start time. A log whose mtime is after the start time is swept normally from a baseline of `ended: false, pauses: 0`, so a drive that began and ended after the bot started still posts.
  2. For each recorded log whose `ended` is false, call `summarize` (in a worker thread, so its lock-status call never stalls the event loop). Post when `notify` is true and the end turned `ended` or `interrupted` since the record, or `pauses` grew. Then record the new state; a log whose end is `ended` or `interrupted` is recorded `ended: true`, so a slow `ended` write after an `interrupted` post posts nothing more.
  3. Drop record entries for logs that no longer exist, for the project's `reports/` directory only (a project the bot serves but whose directory is unreadable keeps its entries).
- Failure rules (design Behavior rules): a `DriveEndError` or any exception from `summarize` for one log is logged and leaves that log's record unchanged, so the next sweep retries it, and the other logs of the sweep still run; a failing `post_message` leaves the record unchanged for that log, so the next sweep retries, and at most one post is made per end once a post succeeds; the record is updated only after the post succeeds (a crash between post and write may repeat a notice, never lose one). The in-memory record holds the new state even when the file write fails, so a failing write is logged once per change and never reposts every sweep.
- The record file is `drive-notices.json` in the per-user `STATE_DIR` (`${XDG_STATE_HOME:-$HOME/.local/state}/code-factory`, never TMPDIR), shape `{"<absolute drive log path>": {"ended": bool, "pauses": n}}`, written atomically (temp file in the same directory, then `os.replace`, as `write_alive` does). A missing or unparseable file is an empty record (logged when unparseable), so a restart then records every old log silently under rule 1. No migration: the bot creates the file on first use and nothing else reads it.
- Wiring: `request_loop` gains optional parameters for the project-to-transport mapping and the bot's start time; `start_up` records `time.time()` once, builds the mapping from the transports `start_board` creates (each served project's board maps to its `DiscordTransport`), and passes both. After `take_request` in each project's iteration, the sweep step runs under its own `try`/`except Exception` that logs and moves on, so neither a failing sweep nor a project without a transport stops request taking, the heartbeat, or the next project. Called without the new parameters, `request_loop` runs no sweep and behaves as at the base.
- Notice text, built by a function the sweep calls, written for a phone and at most `TEXT_MAX` characters including the owner mention:
  - a first line naming the project title and what happened (drive stopped, paused, ended, or interrupted; a pause says it paused until the time in the pause line, as a usage limit), then the reason; a second line with the pass count and cost (cost omitted when `-`);
  - a `Waiting on you:` list of the `new` items, open ones first and answered ones after with `(answered)`, then any older open `handoff` item of the board (not already listed); each as its id, question, and thread URL; an item with no `thread` field is listed without a URL; the section is left out when nothing qualifies;
  - the project title is the board heading `# <title>: Questions`, else the project folder name (the thread label);
  - when the list does not fit under the cap, list items until the cap and end with `…and <k> more`, where `k` is the number of items left out; a header that already holds the cap never loses the header.
- Update the module docstring (it lists what the bot does each `REQUEST_CHECK`) and the `request_loop` docstring.

### `bot/discord_transport.py`

- `DiscordTransport.post_message(text)`: sends one message to the channel the board's threads live in, prefixed with the owner mention, with `allowed_mentions` limited to the owner exactly as `ask` does. A helper returns the thread URL `https://discord.com/channels/<guild id>/<thread id>` with the guild id taken from the channel. Neither touches `render()` (ENG-223 changes it; this ticket adds methods only, hence the dependency). Update the module docstring's one-thread-per-item statement to cover the channel notice.

### `bot/fake.py`

- `FakeTransport.post_message(text)` records the text (as `replies` and `closed` are recorded) and prints it through `out`; its thread URL helper returns a deterministic URL a test can assert. Update the file header's list of printed actions.

### Docs and comments the change makes untrue

Found by search over `bot/`, `docs/`, `README.md`, and the command prompts: `bot/run.py` module and `request_loop` docstrings; `docs/guide.md` module table rows for `run.py` ("starts drive loops, and keeps the `bot.alive` heartbeat") and `discord_transport.py` ("one thread per board item"), and the "Answering questions from Discord" section, which says nothing of a channel notice (add a short paragraph stating when the bot posts and when it stays silent, in rules not measured results); `bot/fake.py` header. `README.md` and the command prompts name no bot sweep. Existing tests that depend on the changed call: every test that pins how `start_up` calls `request_loop` gets the new expected arguments (example: `bot/tests/test_discord.py` `StartupTest`, whose stub takes `(boards, booted)`); a test that calls `request_loop` without the new parameters keeps its assertions.

**Out of scope:** the drive-end script and the `board:` mark (ENG-225); `render()` and `links=` (ENG-223); the footer; `/stop` or any slash command; posting a drive's end as a board item; `control.py status`; migrations.

## Diagrams

```mermaid
flowchart TD
  subgraph read
    L[reports/drive-*.md] --> S[summarize via worker thread]
    B[QUESTIONS.md items] --> S
    R[drive-notices.json] --> D{end turned ended or interrupted, or pauses grew, and notify?}
    S --> D
  end
  subgraph act
    D -->|yes| P[post_message to channel, owner mentioned]
  end
  subgraph record
    P -->|ok| W[write record atomically]
    P -->|fails| K[record unchanged, retry next sweep]
    D -->|no| W
    S -->|DriveEndError| K
  end
```

## Acceptance criteria

All sweep cases below run through the bot in a subprocess with a stand-in `discord` module and a fake transport, against fixture drive logs, as `tests/acceptance/test_take_request.py` does, so they run without discord.py; every case fails at the base, where no sweep exists.

- [ ] On the first sweep after a bot start, a project holding finished logs (`ended` with `stop`, `cap`, and a silent drain with new items) posts nothing and records each log; a second bot run over the same logs also posts nothing. A test fails if a restart posts an old end.
- [ ] A log written after the bot's start time that ends with `stop` and, separately, one that ends `interrupted`, each post exactly once and not again on later sweeps; a log that ends `yield` with new items posts nothing; a silent drain with new items posts; a `running` log with no pause posts nothing. A test fails if any of these posts twice or the wrong ones post.
- [ ] A running log that gains a `paused until` line posts once; a second `paused until` line posts again; sweeps between them post nothing; the pause message says it paused until the time in the line. A test fails if only the first pause posts or if each sweep reposts.
- [ ] When `summarize` fails for one log (a `DriveEndError`, and separately any other exception) nothing is posted for it and its record is unchanged; on a later sweep where it succeeds, it posts once; another project's log in the same sweep still posts. A test fails if the failure ends the sweep, loses the notice, or marks the log seen.
- [ ] When `post_message` raises, the record for that log is unchanged and the next sweep posts it once; when it succeeds the log is not posted again. A test fails if the record is updated before a successful post.
- [ ] A recorded log whose file is deleted loses its record entry and posts nothing; entries of another project's logs stay.
- [ ] Two projects whose logs end in the same sweep produce one post each, each naming its own project title (board heading, and the folder name when the board has no heading).
- [ ] The notice lists `new` items with their thread URLs built from the transport's helper, open before answered, an older open handoff once and never twice when it is also in `new`, an item without `thread` with no URL, and no `Waiting on you:` section when nothing qualifies. When items exceed the cap the text is at most `TEXT_MAX` characters, keeps its header, and ends with `…and <k> more` where `k` is the number left out; a test with enough items to overflow asserts `k` equals the count not listed.
- [ ] The record file lands under `$XDG_STATE_HOME/code-factory` (else `$HOME/.local/state/code-factory`) whatever `TMPDIR` is: a test runs two bot processes with different `TMPDIR` and the second sees the first's record and posts nothing for a finished log. A test fails if the file moves under `TMPDIR`. An unparseable record file is treated as empty and does not crash the bot; the record file is never left partly written (a test interrupts the write between temp file and replace and reads the old content).
- [ ] A sweep step that raises, and a project with no transport, do not stop `take_request` for that or the next project, nor the heartbeat rewrite: a drive request filed for a later project is still taken in the same sweep. A test fails if the sweep step is outside its own `try`.
- [ ] While `summarize` blocks (a test patches it to wait on a thread event), a concurrently running coroutine on the same loop keeps progressing; a test fails if `summarize` runs on the event loop thread.
- [ ] `start_up` passes `request_loop` a mapping that has a transport for each served project and a start time taken once at startup; `request_loop` called with only its previous arguments runs no sweep and behaves as before (every test that pins the old call keeps its assertions except the `start_up` call-shape tests, which the implementer lists).
- [ ] `DiscordTransport.post_message` sends to the board channel with the owner mention and `allowed_mentions` naming only the owner (no `everyone`, no roles); the thread URL helper returns `https://discord.com/channels/<guild id>/<thread id>` for the channel's guild. A test with the stand-in discord objects asserts the send arguments; it fails if `allowed_mentions` is omitted or lists anyone else. `FakeTransport` records `post_message` text.
- [ ] No `docs/guide.md` module-table row or paragraph on the bot's actions says the bot reaches the owner only through item threads, and the guide states when the channel notice is posted and when it is not (review reads it).
- [ ] No INVARIANTS.md regressions

## Open questions

none
