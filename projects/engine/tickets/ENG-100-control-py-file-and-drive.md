# ENG-100: control.py file and drive, and the shared intake state paths

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M2
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**`: `control.py` never calls `gh` or opens, readies, or merges a PR); No owner answer is lost (`bot/**`: `intake.add` stays the single locked, atomic BACKLOG writer `bot/slash.py` depends on)
- **Unverified assumptions**: the question bot (ENG-102) writes `bot.alive` as one `realpath` project dir per line, refreshed at least every `intake.ALIVE_STALE` seconds, and tests here write that file by hand; a sandboxed session and the bot see the same `tempfile.gettempdir()`, so `board.locked(BACKLOG.md)` serializes their appends (design question 4, accepted without a change, BACKLOG follow-up stays open)
- **LOC estimate**: 210 (`scripts/control.py` ~165: argparse, project validation, holder summary, reply cap, `file`, `drive`, request write, bot-serves check; `bot/intake.py` ~45)
- **Depends on**: none
- **On merge**: none
- **Source**: M2 design (`design/M2.md` Contracts: `scripts/control.py`, Drive request file, Bot heartbeat, `bot/intake.py` changes; Behavior rules for `file` and `drive`); criteria M2.3 (shared script, `file` and `drive`) and M2.1 (lock refusal, exit 3); plan `plans/M2-20261118.md` outline A with design questions 1, 3, 4 adopted

## Context

The owner's remote `file` and `drive` actions need one code path that the Discord bot and session commands both run, so the lock check and the request write cannot diverge between front ends. The ordering that keeps a second manager off an interactive session's project is: `lock.sh status` first, refuse on an interactive holder with nothing written, only then write the request. `intake.add`'s duplicate rule is a contract `bot/slash.py` depends on today (a repeat returns `None`), so adding a second source label must not weaken it.

This ticket adds `file` and `drive` only. Until the bot ticket lands no bot writes `bot.alive`, so every `drive` that is not refused exits 4; that is correct, since no bot consumes requests yet. `status` is a later ticket: here it is not a subcommand (a usage error, exit 2).

## Scope

**`scripts/control.py` (new)**, standard library only, run as `python3 scripts/control.py <PROJECT_DIR> file <bug|chore|docs> <summary words...> [--source Discord|session]` and `... <PROJECT_DIR> drive [--source Discord|session]`. Contract per design Contracts and Behavior rules:

- Imports `intake` and `board` from `<plugin>/bot` by a `sys.path` insert relative to `__file__`; runs `lock.sh` as `bash <plugin>/scripts/lock.sh`. Argument and kind/summary/source errors exit 2 (argparse `choices` for kind and `--source`, `intake.SOURCES`; an empty-after-collapse summary also exits 2) before any state is read. `PROJECT_DIR` is resolved with `realpath`; without a regular `TASK-GRAPH.md` it exits 2 with `not a project dir: <path>`. The slug, request key, and bot-serves match all use the resolved path.
- Exit codes: 0 done, 1 unexpected failure (stderr names the failing step and message: `lock.sh status` exits non-zero, or an `OSError`), 2 usage or input, 3 `drive` refused (live `interactive` holder; stdout is the holder summary; no request written), 4 request written but no running bot serves the project, 5 `file` duplicate (nothing written; stdout names the existing item text up to ` (owner via`). Exit 4 for `file` means the item was filed. stdout is one reply message of at most 1900 characters.
- stdout cap: every reply, on every exit, is at most 1900 characters. When it would be longer, the echoed variable text (the bullet or item text, the holder summary) is shortened, its last kept character replaced by `…`, until the reply fits; the fixed parts (the outcome sentence, the `question-bot.sh start` and `drive-loop.sh` commands) are never cut. BACKLOG.md always gets the full bullet. One helper does this for every reply.
- Exit 5 stdout: `intake.add` keeps returning `None` on a duplicate (its contract in the design), so `control.py` names the new item's own text up to ` (owner via `; under the duplicate rule below that text equals the existing bullet's.
- One holder-summary function building `<kind> manager (owner <owner>), mode <mode>, phase <phase>, updated <updated>` from a `lock.sh status` JSON line. It formats like `lock.sh`'s `summary()`: the phase uses Python `%r` (a phase containing an apostrophe prints in double quotes), kind, mode, and updated print as `lock.sh` does for a missing field. A later ticket reuses this function for the status Manager line, so it takes the parsed lock dict and returns a string.
- `drive`: run `lock.sh status <PROJECT_DIR>` (non-zero exit: exit 1, nothing written) → a live holder whose `kind` is exactly `interactive` gives exit 3 with nothing written → otherwise write the request (none, a lapsed lease, a live `drive` holder, and a live lock line with no `kind` field all write it) → bot-serves rule → exit 0 or 4. With a live `drive` holder, exit-0 stdout says the running loop takes one more pass and gives the holder summary; otherwise it says a drive starts in about a minute. Design question 1: a `lock.sh status` failure on `drive` is exit 1 (the specific rule for `status` printing `unavailable` is a later ticket's concern).
- `file`: validate → `intake.add(project, kind, summary, source=...)` → `None` is exit 5 → when `intake.drive_on_answer(project)` is true, write the request, then the bot-serves rule (exit 0 or 4) → otherwise exit 0 and stdout says the next manager run picks it up. No lock check; never commits; stdout names the bullet written. A BACKLOG.md that cannot be written (`OSError`) exits 1.
- Design question 3: when `<PROJECT_DIR>/QUESTIONS.md` does not exist, exit 4 still writes the request and still exits 4, but stdout gives only the normal-shell fallback `bash <plugin>/scripts/drive-loop.sh <PROJECT_DIR>` and omits the `question-bot.sh start` line. With a `QUESTIONS.md`, exit-4 stdout names the request waits for the bot, `bash <plugin>/scripts/question-bot.sh start <PROJECT_DIR>/QUESTIONS.md`, and that same fallback.
- Request write: `intake.drive_request_path(project)`, content exactly two `key=value` lines `at=<ISO 8601 local time>` and `source=<Discord|session>`, via `tempfile.mkstemp(dir=intake.state_dir(), prefix=".drive-request-")` then `os.replace`; a failure removes the temp file (`try/except BaseException`, as `intake.add` does) and is exit 1 with the path. An existing request, or a symlink at the path, is replaced itself; a directory at the path is exit 1.
- Bot-serves rule (reader side, the only rule choosing 0 vs 4): `intake.alive_path()` exists, was modified less than `intake.ALIVE_STALE` seconds ago, and has a line equal to the resolved project dir. A missing or unreadable file means not served.

**`bot/intake.py`**: add `SOURCES = ("Discord", "session")`; `bullet(kind, text, now=None, source="Discord")` writes `(owner via <source>, <date>)`; `add(project, kind, text, now=None, source="Discord")` keeps its locked atomic write (the read, the duplicate check, and the replace all inside one `board.locked(BACKLOG.md)`) and returns `None` on a duplicate. Duplicate rule: the new item is a duplicate only when an existing bullet line's text up to ` (owner via ` equals the new bullet's text up to ` (owner via `, whatever the source; today's substring test over the whole file goes, since it drops an item whose text is a prefix of an existing item's (filing `fix x` beside `- (standalone bug) fix x y`). A session item duplicates a Discord one with the same tag and text; the same text under another tag, or a text an existing item only extends, is not a duplicate. This also changes what the Discord slash commands treat as a duplicate today, in the same direction; add `drive_on_answer(project)` with the behavior of `run.drive_on_answer` (`^driveOnAnswer:\s*true\b` in `PROJECT.md`, a missing file is false); add `state_dir()` (`$XDG_STATE_HOME/code-factory`, or `~/.local/state/code-factory` when unset or empty, expanded, created when missing), `drive_request_path(project)` (`<state_dir>/drive-<key>.request`, `key` = first 16 lowercase hex of `sha1(realpath(project))`, the same key `scripts/drive-loop.sh` uses), `alive_path()` (`<state_dir>/bot.alive`), and `ALIVE_STALE = 30`. The path functions read the environment at call time. Leave `run.drive_on_answer` and `run.STATE_DIR` as they are (the bot ticket moves the callers), and touch no other `bot/run.py` or `bot/slash.py` code; the existing call `intake.add(pdir, kind, summary)` keeps working unchanged.

**`scripts/allow.sh`**: add the always-allowed rule `Bash(python3 $scripts/control.py *)`, and the header comment's list of always-allowed scripts, which becomes untrue without it.

**Tests**: new `tests/acceptance/test_control.py` (`ScratchCase`; runs `python3 control.py` as a subprocess with `s.env`; table cases over every exit of `file` and `drive`; the test writes `bot.alive` itself; an interactive lock via `lock.sh acquire` with `CLAUDE_CODE_SESSION_ID`, a drive lock via `CODE_FACTORY_LOCK_OWNER=drive-x`, `PROJECT.md` with and without `driveOnAnswer: true`, a lapsed lease as `test_lock.py` makes it). `bot/tests/test_intake.py` gains source label, cross-source duplicate, and the `state_dir` empty/unset `XDG_STATE_HOME` cases. `tests/acceptance/test_allow_coverage.py` gains an assertion for the new rule beside the existing `ticket-lint.py` one. Existing `test_intake.py` tests that pin the bullet text keep their expected values (`source` defaults to `Discord`).

**Docs**: `CHANGELOG.md` `## Unreleased` entry. The `bot/intake.py` module docstring, which says the module is used by the Discord slash commands and that each item comes from chat, becomes untrue once the new `scripts/control.py` imports it. No README or guide change: no command or slash command exists yet that users run. The `commands/manage.md` Backlog intake sentence that limits filed items to Discord is the session-commands ticket's (ENG-103 Scope), not this one's.

**Out of scope:** `status` subcommand; `bot/slash.py` and `bot/run.py` changes (request consumer, heartbeat writer, `filed` removal, caller moves); `commands/file.md`, `commands/drive.md`, `commands/manage.md`; `docs/guide.md` and `README.md`; any `lock.sh` or `drive-loop.sh` change; the `board.locked` `TMPDIR` follow-up; a `lean` request key.

## Diagrams

```mermaid
flowchart LR
  P["scripts/control.py"] -->|"drive: lock.sh status (JSON line), read"| L["manager lock (per-user state dir)"]
  P -->|"file: intake.add, locked atomic append"| B["BACKLOG.md"]
  P -->|"file opted in, drive: drive-KEY.request, atomic replace"| Q["per-user state dir"]
  P -->|"bot serves? mtime and project line, read"| A["bot.alive (written by the bot, later ticket)"]
  P -.->|"imports"| I["bot/intake.py"]
```

`drive` order: read (`lock.sh status`) then act (refuse with exit 3, or write the request) then record (bot-serves check picks 0 or 4); a refusal never reaches the write.

## Acceptance criteria

- [ ] `drive` with a live `interactive` holder exits 3, stdout is the holder summary in `lock.sh`'s format, and no request file exists in the state dir afterwards. A test fails if the request is written before the lock check (check the path is absent after the call).
- [ ] `drive` with no lock, with a lapsed lease, and with a live `drive` holder writes the request (content exactly the `at=` and `source=` lines with the given `--source`); with a live `drive` holder stdout names the holder summary and the extra pass, and exits 0 when a fresh `bot.alive` lists the project.
- [ ] Bot-serves table for `drive` (and `file` with `driveOnAnswer: true`): fresh `bot.alive` listing the project exits 0; missing, stale (via `os.utime`), and fresh-but-not-listing the project each exit 4 with the request still written. A test fails if staleness or the project match is dropped.
- [ ] The holder summary uses `%r` for the phase: a test with a phase containing an apostrophe expects what `lock.sh` prints after `HELD` for the same lock (the apostrophe phase prints in double quotes).
- [ ] `PROJECT_DIR` given as a symlink to the project and with a trailing slash: the request key and the `bot.alive` match use the resolved path, so a `bot.alive` listing the resolved path gives exit 0 and the request file name equals `intake.drive_request_path` of the resolved path. A missing dir, a file, and a dir without `TASK-GRAPH.md` exit 2 with `not a project dir: <path>` and write nothing.
- [ ] Exit 2 and nothing written for: unknown kind, missing or whitespace-only summary, bad `--source`, and `status` (not a subcommand until its own ticket); a usage error exits before any state is read (the state dir is untouched).
- [ ] `file` writes the bullet with `(owner via <source>, <date>)`, default source `session`; with `driveOnAnswer` not true it exits 0, writes no request, and says the next manager run picks it up; with it true and a serving bot it exits 0 and says a drive starts; with it true and no serving bot it exits 4 with the item filed and the request written.
- [ ] `file` duplicate: the same tag and text from either source exits 5, BACKLOG.md is byte-identical, no request is written, and stdout names the existing item text up to ` (owner via`. Same text under a different tag is appended. (respec 1) A new text that an existing bullet with the same tag only extends (the existing text starts with the new one) is appended and exits 0; a test fails if the duplicate check is a substring test over the file.
- [ ] (respec 1) Concurrent filing: several `control.py file` subprocesses started together on one project with distinct summaries all exit 0 and leave each bullet in BACKLOG.md exactly once; two started together with the same tag and text leave one bullet, one exiting 0 and the other 5.
- [ ] (respec 1) `bot/tests/test_intake.py` pins the lock deterministically: while the test holds `board.locked` on the BACKLOG.md path and writes another bullet into the file, an `add` started in that window has not written; after the release the file holds both bullets, `add`'s once. When the bullet the test writes in the window is the same item, `add` returns `None` and the file keeps one copy. The test fails if `add` writes without the lock or reads BACKLOG.md before taking it.
- [ ] (respec 1) stdout cap: `file` with a summary of a few thousand characters exits 0, its stdout is at most 1900 characters and ends the echoed bullet with `…`, and BACKLOG.md holds the full bullet; the exit-4 reply for such a summary still contains both commands whole. A drive refusal whose lock has a phase of a few thousand characters prints a holder summary cut the same way within 1900 characters. A test fails if the cap is dropped or applied by cutting the end of the whole reply.
- [ ] (respec 1) A live lock line with no `kind` field does not refuse `drive`: the request is written and the exit is 0 or 4 by the bot-serves rule.
- [ ] `file` when BACKLOG.md is a directory exits 1 and writes nothing; `drive` when the request path is a directory exits 1 and leaves no `.drive-request-*` temp file; a repeat `drive` replaces an existing request (newer `at` and `source` win) and a symlink at the request path is replaced, not followed.
- [ ] `drive` exits 1 (stderr names the lock step, nothing written) when `lock.sh status` exits non-zero (a test can make the state dir uncreatable, for example `XDG_STATE_HOME` under a regular file).
- [ ] Design question 3: with no `QUESTIONS.md`, exit 4 still writes the request and its stdout contains the `drive-loop.sh <PROJECT_DIR>` fallback but not `question-bot.sh start`; with a `QUESTIONS.md`, stdout contains both.
- [ ] `bot/tests/test_intake.py`: `bullet` and `add` write the given source label and default to `Discord`; a Discord item and a session item with the same tag and text are duplicates in both orders (`add` returns `None`, file unchanged); `state_dir` ends in `code-factory` under `$XDG_STATE_HOME`, and with `XDG_STATE_HOME` unset and set to the empty string gives `~/.local/state/code-factory`, creating the dir; `drive_request_path` is stable for a symlinked and a plain path to one project and equals the key `drive-loop.sh` derives (a test compares against `sha1` of `realpath`).
- [ ] `scripts/allow.sh` prints the rule `Bash(python3 <scripts>/control.py *)` and `test_allow_coverage.py` asserts it; the allow.sh header comment names `control.py` among the always-allowed scripts.
- [ ] Existing `test_intake.py` and `bot/tests/test_discord.py` tests pass with their assertions unchanged, and `run.drive_on_answer` still exists and is called as before.
- [ ] `lint` (`py_compile`, `bash -n`, `shellcheck`) passes; `commands.unit` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-18

- Underspecified: no test failed if `intake.add` dropped `board.locked`; the duplicate rule ("text before ` (owner via `") read as today's substring test, and exit 5's stdout source was unstated; the 1900-character cap had no rule for a long summary or holder summary.
- Changed: duplicate is whole-text equality per bullet (an extending text is appended); exit 5 echoes the new item's text; a cap helper cuts only the echoed text with `…`; a lock line without `kind` does not refuse; the `bot/intake.py` docstring is in Scope; new criteria for concurrent filing, a deterministic held-lock test, the cap, and the no-`kind` lock.
- Branch work: none exists yet (the ticket never reached implementation).
