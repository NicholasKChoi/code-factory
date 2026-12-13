# ENG-225: Mark the board in drive logs and classify a log's end with `drive-end.py`

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M5
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (the new script calls no `gh`); Rules agree across agents and Plugin paths stay portable (the two prose sentences edited in `commands/manage.md` stay absolute-path free and consistent with the guide); No owner answer is lost (the script only reads `bot/board.py`, and a test fails if it writes a board)
- **Unverified assumptions**: none
- **LOC estimate**: 230 (`scripts/drive-end.py` `classify`, `summarize`, `End` about 215; `scripts/drive-loop.sh` mark line about 12; tests, fixtures, and doc text excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: M5 criterion M5.1; `design/M5.md` (Contracts: `board:` mark line, `scripts/drive-end.py`; Behavior rules: board mark, classify); `plans/M5.md` outline D and Design questions 5 and 10

## Context

A drive loop's end is only readable by a person scanning `reports/drive-<stamp>.md`; nothing tells the owner on a phone that a drive stopped, paused, or left items waiting. This ticket adds the two pieces the later tickets build on: the loop marks the board's next id in its log, and a new stdlib script decides what a log's end means for the owner. The bot post (ENG-226) and the prompt footer (ENG-227) only call what this ticket defines.

## Scope

### Mark line in `scripts/drive-loop.sh`

- Right after the log is created (after the no-clobber name loop that sets `log`), and before the `# drive loop:` header line, discovery, or any pass, write one line to the log: `HH:MM board: Q<n> <QUESTIONS.md path>`, where `Q<n>` is the board's `next:` value and the path is the absolute `<project>/QUESTIONS.md`. When the board file is missing, unreadable, or has no `next: Q<n>` line, write `HH:MM board: none`.
- Writing the line never fails or ends the loop (the script runs under `set -euo pipefail`; a failing read in the mark step must not exit it).
- Update the header comment's description of the log (it lists what the log holds) to mention the mark line. The same description in `docs/guide.md` (the paragraph that says a failed pass "is logged in `reports/drive-<time>.md`, which records each pass's cost, ...") and `commands/manage.md` Mode `drive` (the sentence ending "to `reports/drive-<time>.md`") names the log's contents; each gets the mark line added so neither is untrue. The log's first line is now the mark, so every test that asserts the first log line is the `# drive loop:` header (example: `tests/acceptance/test_drive_loop.py` `test_log_names_are_exclusive_and_sorted_under_a_frozen_clock`) is edited to expect the header after the mark; tests that locate the header by search are unaffected.

### `scripts/drive-end.py` (new, executable, stdlib only)

Header comment states the contract below (usage, stdout forms, exit codes, callers), as `scripts/drive-cost.py` does for its own. Python modules cannot import a hyphenated name, so ENG-226 and ENG-227 load it by path (`importlib.util.spec_from_file_location`) and call the names below.

CLI: `drive-end.py classify <drive log> [<QUESTIONS.md>]`. Exit 0 on success, 2 on a usage error (no subcommand, an unknown subcommand, a wrong argument count), 1 when the log, or a board named on the command line, cannot be read (message on stderr). The `footer` subcommand is added by ENG-227, not here.

`classify` prints exactly these `key: value` lines, one per key, in this order: `end`, `class`, `reason`, `passes`, `cost`, `new`, `notify`, `pauses`. Meanings (design `Contracts`):

- `end`: `ended` when a line matches `^\d\d:\d\d ended$`; else `interrupted` when no live manager lock for the project (`lock.sh status <PROJECT_DIR>`, the project being the log's grandparent directory, `reports/..`) has an owner that starts with `drive-` and the log's mtime is more than 120 s old; else `running`. `lock.sh` is called only when the log has no `ended` line and its mtime is old; a failure of that call is an error (exit 1), never a guess.
- `class`: from the log's lines, first match in this order: a `stopped before pass <N>: an interactive session` line is `yield`; `stopped at the <N>-pass cap` is `cap`; any other `stopped` line is `stop`; a `pass <N> not run: next.sh pick wait` line is `wait`; the same with `drained` is `drained`; a last `pass <N>: ... changed=no` line is `nochange`; with `end: running` and a last non-pass line that is a `paused until` line, `pause`; otherwise `none`. When a kind of line appears more than once, the last one decides.
- `reason`: for `yield`, `cap`, `stop`, and `pause`, the matching line's text after `HH:MM `; for `wait` and `drained`, the pick's reason (the parenthesized text of the `not run` line); `-` for `nochange`, `none`, or an empty reason.
- `passes`: the count of `HH:MM pass <N>: ` lines (the `not run` and `hit the usage limit` lines are not counted). `pauses`: the count of `paused until` lines.
- `cost`: the value of the last `total cost:` line, or `-`.
- `new`: space-separated ids `Q<n>` (ascending by number) of board items whose number is at least the `board:` mark's `Q<n>` and that are open or answered (an item that is queued and unanswered is neither), or `-`. The board read is `<QUESTIONS.md>` when the argument is given; otherwise the mark's path. A log with no `board:` line, or with `board: none`, gives `-` (a log written before this change classifies this way). A board path from the mark that no longer exists gives `-`. Read the board with `bot/board.py` `parse` and `is_open`, imported by path (`sys.path.insert`, as `bot/board.py` imports `scripts/mdtable.py`); do not copy its parser.
- `notify`: `yes` or `no` by the design's table: ended with `stop` or `cap` is yes; ended with `yield` is no whatever `new` holds; ended with `wait`, `drained`, `nochange`, or `none` is yes exactly when `new` is not `-`; `interrupted` is always yes; `running` with `pause` is yes, `running` with any other class is no.

Importable API (the contract ENG-226 and ENG-227 use, names exact):

- `summarize(log, board=None) -> End`: `log` and `board` are paths; `board=None` means the mark's path. `classify` prints exactly what `summarize` returns.
- `End`: a dataclass with fields `end` (str), `cls` (str, the `class` value), `reason` (str), `passes` (int), `cost` (str), `new` (list of `"Q<n>"` strings, empty for `-`), `notify` (bool), `pauses` (int).
- `DriveEndError`: raised by `summarize` for an unreadable log or named board and for a failed `lock.sh` call; the CLI maps it to exit 1.

### Docs and comments the change makes untrue

Found by search over `docs/`, `commands/`, `scripts/`, and the tests: the three places under "Mark line" above (`drive-loop.sh` header comment, `docs/guide.md` drive log paragraph, `commands/manage.md` Mode `drive` log sentence). `scripts/control.py` `last_drive_lines` and `scripts/drive-cost.py` ignore lines they do not match, so neither changes. No base-group allow rule is added: no agent or command calls `drive-end.py` (the bot and the hook run it directly).

**Out of scope:** the `footer` subcommand (ENG-227); the bot's sweep, notice record, and post (ENG-226); `control.py status` reading `summarize()`; a migration (the log gains a line every reader ignores, and no state file format changes).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A loop run over a project whose board has a `next: Q<n>` line writes `HH:MM board: Q<n> <absolute QUESTIONS.md path>` as the log's first line, before the `# drive loop:` header; the test reads the log of a real `drive-loop.sh` run on the stubbed `claude`, and fails on a base loop that writes no such line.
- [ ] A loop run with no `QUESTIONS.md`, one with no `next:` line, and one where the board path cannot be read (a directory in its place) each write `board: none` and still run to `ended` with exit 0; a test fails if the mark step ends the loop.
- [ ] `classify` prints the eight keys in the stated order, one line each, for every fixture log; a test fails on a missing, extra, or reordered key.
- [ ] One fixture log per `class` value (`stop`, `pause`, `wait`, `drained`, `nochange`, `cap`, `yield`, `none`) classifies to that class with the expected `end`, and `reason` is the line text or pick reason (not `-`) for the classes that have one and `-` for `nochange` and `none`; a test fails if any class is detected from the wrong line (for example `stopped at the 20-pass cap` reported as `stop`, or `yield` as `stop`).
- [ ] A log with two `stopped` lines classifies by the last one; a log whose last pass line has `changed=yes` is not `nochange`; a `paused until` line followed only by pass lines is `pause` while `end` is `running`, and the same log with an `ended` line is not `pause`.
- [ ] `end` is `ended` with an `ended` line; `interrupted` with no `ended` line, a log older than 120 s (set by the test with `os.utime`), and no live lock; `running` for the same log with a live `drive-` lock held through `lock.sh`, `running` for a fresh log with no lock, and `interrupted` when the live lock's owner is an interactive session (not a `drive-` owner). The old log with a held `drive-` lock fails the test if `end` comes out `interrupted`.
- [ ] `notify` follows the table: one test row per (end, class, new empty or not) combination the design lists, including `ended`+`yield` with items new (`no`), `ended`+`wait` with and without new items, `interrupted` (`yes`), `running`+`pause` (`yes`), and `running` with any other class (`no`); a test fails if `yield` notifies or if a silent drain with new items does not.
- [ ] `new` lists items at or above the mark that are open or answered, ascending, and excludes items below the mark, queued unanswered items, and items that are not on the board; a mark whose board has none of those gives `-`. A log without a `board:` line gives `-` even when the board holds open items. With the `<QUESTIONS.md>` argument given, that board is read instead of the mark's path; a board argument that cannot be read exits 1 with a message on stderr.
- [ ] `passes`, `pauses`, and `cost` are counted from the log: two `paused until` lines give `pauses` 2; `not run` and `hit the usage limit` lines are not counted as passes; a log with no `total cost:` line gives `-`.
- [ ] Exit codes: no subcommand, an unknown subcommand (including `footer` until ENG-227), and a missing log argument exit 2; an unreadable log exits 1; a failing `lock.sh` call (the test makes it fail) exits 1 and never prints `end: interrupted`.
- [ ] `summarize(log, board)` returns an `End` whose fields equal what `classify` prints for the same log (`new` as a list, `notify` as a bool, `passes` and `pauses` as ints), imported by path as ENG-226 will import it; `DriveEndError` is raised for an unreadable log.
- [ ] Pre-existing tests keep their assertions except the first-log-line assertion named in Scope; in particular `control.py status` and `drive-cost.py` give the same output on a log with and without a mark line.
- [ ] No `docs/guide.md` or `commands/manage.md` paragraph that lists what the drive log records omits the `board:` mark line (review reads both).
- [ ] No INVARIANTS.md regressions

## Open questions

none
