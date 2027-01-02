# ENG-336: Auto-accept opted-in board items after a window, with a "Going with" line and an Override button

- **Type**: Feature
- **Component**: bot
- **Milestone**: M8
- **Priority**: high
- **Risk**: high
- **Invariants**: No owner answer is lost (`bot/**`); State upgrades are never skipped (this ticket changes no template or state format: the `auto` field and the `autoAccept` block come from ENG-332 and ENG-335); Rules agree across agents (`docs/guide.md` is the only prose edited); Plugin paths stay portable (no prose path is added)
- **Unverified assumptions**: discord.py `discord.ui.Button` accepts a `custom_id` of the form `cfq:<qid>:override` and a view of the options plus one more button (at most 25 components per view; the options of a board item are a few letters); Discord renders the markup `<t:<unix seconds>:...>` as a time in the reader's zone (a client feature; tests read the text only); an interaction's `custom_id` reaches `Router.on_interaction` unchanged, so `rpartition(":")` yields the question id and the word `override`
- **LOC estimate**: 210 (`bot/board.py` `auto_accept` reader and duration parse ~60, `record_answer` guard ~8; `bot/sync.py` stamp in `post`, `autoaccept`, Override branch in `handle`, `settle` ~100; `bot/discord_transport.py` `buttons` and `render` ~20; `bot/fake.py` ~3; tests and docs extra)
- **Depends on**: ENG-331, ENG-332, ENG-333, ENG-335, ENG-334
- **On merge**: none
- **Source**: M8.3; design/M8.md C5 (autoAccept), C6 (`auto`), C9, Behavior rules "auto-accept stamp", "auto-accept fire", "Override"

## Context

Once the retro shows an item class is answered with the bot's recommendation nearly every time, the owner can opt that class in (`autoAccept` in REPO.md), and the bot then answers it with the recommendation after a window unless the owner taps Override. This lands in `Sync`, the loop that carries owner answers into QUESTIONS.md, so the rule is that an owner answer, by any route, always beats a pending auto answer and is never overwritten by one.

## Scope

Paths are at `origin/main` plus the end state of ENG-331 (`board.CLASSES`, `AUTO_CLASSES`, `item_class`, `record_answer(path, qid, text, source, thread=None, now=None)` logging each `set`), ENG-332 (`auto` and `digest` accepted by `check_fields`, ordered after `criterion`), and ENG-335 (the `autoAccept:` block in `templates/REPO.md`: keys `triage`, `digest`, `confirmation`, `decision`, each `""` by default). No write to `auto` exists before this ticket.

`bot/board.py`:
- `auto_accept(factory) -> {class: seconds}` reads `<factory>/REPO.md`'s `autoAccept:` block by hand (stdlib only; the frontmatter's indented `key: value` lines under `autoAccept:`, values bare or quoted, trailing `# comment` ignored). `factory` is the grandparent of the board's directory. A duration is `<n>m`, `<n>h`, or `<n>d` with `n` a positive integer (`30m`, `12h`, `2d`); `""` is off. Only an opted-in class appears in the result. A value in any other form (`0m`, `1w`, `soon`) is off with one log warning. A key outside `AUTO_CLASSES` is ignored with one stderr line. A missing `REPO.md`, frontmatter, or `autoAccept` block, a class key that is missing, or a value that is not a block (a scalar such as `autoAccept: false`) reads as nothing opted in, and never raises. Each distinct warning is emitted once per process, not once per call, because `Sync` calls the reader every 2 s. Add a line about it to the module docstring.
- `record_answer` gains a keyword `unanswered=False`. When true and the item already has an answer at the moment the board lock is held, it returns `unchanged`, writes nothing, and appends no log line. `Sync.autoaccept` is its only caller that sets it: the manager's `board.py answer` and a terminal answer write under the board lock, not `Sync.lock`, so without it an auto answer could overwrite an owner answer that landed after `autoaccept` read the board. Keep the ENG-331 behavior for every call that leaves it false.

`bot/sync.py`:
- `Sync.post` (the path for a new thread and for a reused thread through `post_into`): before the transport renders the item, compute the item's `auto`. It is stamped only when all hold: `auto_accept` lists `item_class(item)`; the item is open (no answer, not queued); its `recommendation` starts with an option letter that `options(item)` has; it has no `auto` field yet. The value is the clock's now plus the window, in the field's `YYYY-MM-DDTHH:MMZ` UTC form (minute precision). The transport gets a copy of the item that carries it, so the "Going with" line shows on the first post, and it is persisted in the same `board.set_fields` call that writes `thread`. If the post raises, nothing is persisted and the next reconcile stamps again; if the item was deleted while posting, nothing is written (the existing `KeyError` path). An item already posted before the class was opted in is never stamped (`post` is the only stamp site). `handoff`, `repro`, and `check` items and queued items are never stamped.
- `Sync.autoaccept()` (new): one pass over the board under `self.lock`, reading the board and `auto_accept` fresh inside the lock. For each item that has a thread this sync owns and a numeric `auto` deadline the clock has reached:
  - the item is answered, or `auto` is `off`: skip;
  - its class is no longer in `auto_accept`, or its recommendation no longer names an option: clear `auto` (`set_fields` with an empty value) and record no answer;
  - otherwise `record_answer(..., "<letter>) <option text>", "auto", thread, unanswered=True)`, the same answer text a button press records. On `set` it posts a thread reply naming the option (letter and text) and says it was chosen automatically, and after leaving the lock calls `on_answer(qid)` as `handle` does. On `unchanged` or `gone` it does nothing more.
  The clock is `Sync.clock`, so tests inject it.
- `watch` calls `autoaccept()` on every tick, whether or not the board changed; `start` calls it last, after `reconcile` and after the missed owner replies have been handled, so an owner reply sent while the bot was down wins, and an item overdue at startup fires at once.
- `Sync.handle` takes an Override press (`answer.option == "override"`, lower case, handled before the option-letter lookup so it never becomes answer text) after the existing checks for an unknown thread and for a stale button. Under `self.lock`, for an open item whose `auto` is a deadline it sets `auto` to `off` and replies in the thread that the item is waiting for the owner. It records no answer and does not call `on_answer`. For an item with no pending auto answer (`auto` is `off` or absent, a second press, or the item already answered) it replies that nothing is pending and changes nothing.
- `Sync.settle`: an item whose `answered` source is `auto` is not archived as "answered outside Discord"; it behaves as a `discord` answer (the thread stays open until the item is deleted). Update the module docstring (answers also arrive from the auto deadline; Override).

`bot/discord_transport.py`:
- `buttons(item)`: when `auto` is a deadline (not `off`, not absent), add one more button labelled `Override`, `custom_id = BUTTON + "<qid>:override"`, after the option buttons. Otherwise the view is as today. `Router.on_interaction` already splits the id at its last `:`, so it passes `option="override"` with the question id; it needs no change beyond what the test shows.
- `render(item, label)`: when `auto` is a deadline, add a line naming the recommended option (its letter and text) and the deadline as a Discord timestamp built from it (`<t:<unix seconds>:...>`). The line sits in the header part that the length-cutting never drops, so a long body is shed before it is. Without a deadline the output is byte-identical to today.

`bot/fake.py`: `tap <Q> override` sends an `Answer` with `option="override"`, as `Router` does. Today `tap` upper-cases its text, so the word must not be upper-cased (`tap Q1 b` still means option `B`). Update the module docstring's command list.

Tests, following the nearest siblings: `bot/tests/test_sync.py` (FakeTransport, an injected `clock`, and a scratch factory layout `<factory>/REPO.md` with `<factory>/projects/<slug>/QUESTIONS.md`, since the board's grandparent must hold the REPO.md); `bot/tests/test_board.py` for `auto_accept` and the `record_answer` guard; `bot/tests/test_discord.py` for `buttons` and `render` (needs discord.py; runs in CI and skips locally). Existing tests: searched `bot/tests` for the `tap` driver, `buttons`, `render`, and a board with no REPO.md. No existing test sets `autoAccept`, so each keeps its assertions and results (a board with no REPO.md opts in nothing); only the `Driver` terminal-session test may gain a new tap case.

Docs made untrue (searched `docs/`, `references/`, `bot/`): `docs/guide.md` "How questions work" says only tap, reply, or type answer an item and lists no auto answer; add a bullet for auto-accept (the `autoAccept` setting per class, the "Going with" line, Override, and that auto answers are logged apart and never counted in the acceptance rate), without quoting any rate or window. The `bot/sync.py` module docstring says answers go through `board.set_answer` (ENG-331 edits that part; keep the two edits consistent). `templates/REPO.md` and `templates/QUESTIONS.md` are edited by ENG-335 and ENG-332.

**Out of scope:** the `autoAccept` template block and migration (ENG-335), the `auto` field's validation (ENG-332), the answer log and `item_class` (ENG-331), any hard gate on the logged rate, turning any class on, Discord timestamp styling beyond the form above, and a Discord limit of 25 components per view when an item has 25 options (`buttons` already caps the options at 25, and no board item has that many).

## Diagrams

```mermaid
stateDiagram-v2
  [*] --> NoAuto: post, class off or no usable recommendation
  [*] --> Pending: post, class opted in (auto = now + window, shown as Going with)
  Pending --> Off: Override press (auto: off, reply)
  Pending --> Answered: owner tap or reply first (no auto answer ever fires)
  Pending --> Cleared: deadline passed, class turned off or recommendation gone (auto cleared, no answer)
  Pending --> AutoAnswered: deadline passed, item open, class on (record_answer source auto, reply, on_answer)
  Off --> [*]
  AutoAnswered --> [*]
```

```mermaid
flowchart LR
  W[watch tick / start] --> A[Sync.autoaccept under Sync.lock]
  A -->|read board, autoAccept fresh| B[QUESTIONS.md]
  A -->|record_answer unanswered=True source auto| B
  A -->|reply naming the option| T[transport thread]
  A -->|after the lock| N[on_answer]
  O[Override press] --> H[Sync.handle under Sync.lock] -->|set_fields auto off| B
```

## Acceptance criteria

- [ ] `board.auto_accept` returns seconds for each opted-in class and only those: `30m`, `12h`, and `2d` give 1800, 43200, and 172800; a class set to `""` or missing is absent; `0m`, `1w`, and `soon` are absent with a warning; a key outside `AUTO_CLASSES` (such as `handoff`) is absent with one stderr line; a missing REPO.md, a missing `autoAccept` block, and a scalar `autoAccept: false` all give an empty map and raise nothing. Two calls with the same bad value emit its warning once.
- [ ] A new item of an opted-in class with a recommendation whose letter is an option, posted through `Sync.post` with the injected clock at a known time, ends with `auto` equal to that time plus the window (minute precision, UTC), written in the same board update as `thread`, and the item the transport was handed already carried it. The same holds for an item posted through `post_into` after a follow-up reuses a thread.
- [ ] No `auto` is written, and the post is otherwise as today, for each of: a class not opted in; an opted-in class with no recommendation, or a recommendation whose letter is not an option; a `handoff`, a `repro`, and a `check` item; a queued item while it is queued (stamped only once promoted and posted); an item with `auto: off` already set; an item already posted before the class was opted in, across a reconcile. A test fails if any one of these stamps.
- [ ] If the transport's post raises, the board has no `auto` and no `thread`, and the next reconcile posts and stamps again.
- [ ] With the clock before the deadline `autoaccept()` changes nothing. Once the clock reaches the deadline, it records the answer `<letter>) <text>` of the recommended option with source `auto` (the board's `answered` field ends in `auto`, and the answer log has a line with source `auto`), posts one reply naming that option, and calls `on_answer` once. A second call does nothing more.
- [ ] A deadline that passed while the bot was down fires on `start()`; an owner reply made while the bot was down, handled through `missed`, wins, and no auto answer follows it.
- [ ] A class turned off in REPO.md after stamping: at the deadline `auto` is cleared and no answer, reply, or `on_answer` follows. An item already answered by a tap, a reply, or a terminal answer before the deadline never fires.
- [ ] An owner answer that lands on the board after `autoaccept` has read it and before it writes (a test makes it land there) is never replaced: the board keeps the owner's text, the reply and `on_answer` are not sent for it, and no `auto` log line is written. `record_answer` with `unanswered=True` on an answered item returns `unchanged` and writes neither the board nor the log; with it false, behavior is as ENG-331 left it.
- [ ] A tap and the deadline in the same tick: whichever takes `Sync.lock` first answers and the other finds the item answered, so exactly one answer is recorded and `on_answer` is called once.
- [ ] After an auto answer, `reconcile` does not close the thread with an "answered outside Discord" message, and the thread stays mapped until the item is deleted; a terminal answer still does.
- [ ] An Override press on an item with a deadline sets `auto` to `off`, replies that the item is waiting for the owner, records no answer (the item has no `answer`), writes no answer-log line, and does not call `on_answer`. A second press, a press after the item was answered by any route, and a press on an item that never had `auto` each reply that nothing is pending and leave the board unchanged. After an Override the deadline passes and `autoaccept()` records nothing. A press whose question id is an earlier item of the thread is refused as a stale button.
- [ ] `tap <Q> override` in `fake.py` drives the same Override path (a driver session test: the item has `auto: off` afterwards and is not answered), and `tap Q1 b` still answers option `B`.
- [ ] `buttons(item)` has a button labelled `Override` with `custom_id` `cfq:<qid>:override` after the option buttons only when `auto` is a deadline; with `auto: off`, or no `auto`, the buttons are exactly the option buttons as today. A test presses it through `Router.on_interaction` and sees `auto: off` on the board.
- [ ] `render(item, label)` for an item with a deadline contains a line with the recommended option's letter and text and a `<t:<unix seconds>` timestamp equal to the deadline, and still contains it when the body is long enough to be cut; for an item without a deadline, or with `auto: off`, it is byte-identical to the output at the base.
- [ ] `docs/guide.md` "How questions work" describes auto-accept (opt-in per class, the "Going with" line, Override, auto answers kept out of the acceptance rate) and quotes no window or rate.
- [ ] `python3 -m unittest discover -s bot/tests` passes (the discord cases run where discord.py is installed), and no test edits an existing assertion.
- [ ] No INVARIANTS.md regressions

## Open questions

none
