# ENG-227: Show a stopped drive and open board items in the prompt footer instead of `idle`

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M5
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (the new subcommand calls no `gh`); No owner answer is lost (the subcommand only reads boards through `bot/board.py`, and a test fails if it writes one); Rules agree across agents and Plugin paths stay portable (the search of `commands/` finds no statement of the footer label, so no prose there changes)
- **Unverified assumptions**: `$.process.run` in the hooks module returns `{ exitCode, stdout }` and rejects or returns a non-zero `exitCode` when `timeoutMs` passes (the existing calls in `hooks/register.ts` already rely on both; no test can run the module)
- **LOC estimate**: 130 (`scripts/drive-end.py` `footer` about 100; `hooks/register.ts` about 25; tests and doc text excluded)
- **Depends on**: ENG-225
- **On merge**: none
- **Source**: M5 criterion M5.3; `design/M5.md` (Contracts: `scripts/drive-end.py` `footer`; Behavior rules: footer); `plans/M5.md` outline F and Design questions 9 and 10

## Context

With no manager running, the prompt footer reads `◇ factory: idle`, even when a drive stopped on an error or the owner has open board items. This ticket adds the `footer` subcommand ENG-225 left unknown (it exits 2 today) and has `hooks/register.ts` show its output in place of `idle`. The module has no TypeScript test harness at the base, so the decision logic, including the label text, lives in the script and the hook only calls it and shows what it prints.

## Scope

### `scripts/drive-end.py`: `footer` subcommand (ENG-225's end state: `summarize(log, board=None) -> End`, `End`, `DriveEndError`)

- `drive-end.py footer <FACTORY_DIR> [--disconnected]`. Exit 0 on success, 2 on a usage error (a wrong argument count, or an option other than `--disconnected`), 1 when `<FACTORY_DIR>/projects` cannot be listed (message on stderr). Update the header comment's usage, stdout forms, exit codes, and callers; remove the statement that `footer` is unknown.
- Stdout is one line, or nothing at all when nothing waits. The line is the full label: `◇ factory: <footer>`, or `◇ factory: disconnected · <footer>` when `--disconnected` is given, where `<footer>` is the parts below. Parts are joined with ` · `: first one `<slug> drive stopped` per stopped project, projects in name order, then `<n> open` last. `<n>` is the count of board items for which `bot/board.py` `is_open` is true, summed over every project's `QUESTIONS.md`; `0 open` is omitted (plan Design question 9). `<slug>` is the project directory name.
- A project is stopped when its newest drive log (last `reports/drive-*.md` by name; a project with none is not stopped) has `summarize(log)` giving `end` `ended` with `class` `stop` or `cap`, or `end` `interrupted`, and no live lock of any owner for the project (`lock.sh status <project dir>`, called for a project that passed the first test). A live interactive lock on a project with a stopped drive hides that project's part. A project with `class` `yield`, `wait`, `drained`, `nochange`, `none`, or `pause`, or `end` `running`, is not stopped.
- Boards are read through `bot/board.py` `parse` and `is_open`, imported by path as ENG-225 does (plan Design question 10); do not copy the parser.
- A project whose board, log, or lock call cannot be read (`DriveEndError`, an unreadable file) contributes nothing, with the reason on stderr; it never makes the line claim a stop, and the other projects still count. A directory under `projects/` with no `QUESTIONS.md` has zero items; a missing `projects/` directory exits 1.
- Both files are shared with ENG-225, which this ticket depends on, so the `footer` code is written on its end state.

### `hooks/register.ts`

- `locate()` already reads the state dir from `locate.sh` and discards it; it returns the state dir as well as the repo, still keeping the checks it makes.
- In `poll`, only when no lock of this repo is held (the branch that leaves `text` at the resting label), run `python3 ${root}/scripts/drive-end.py footer <state dir>` with `timeoutMs: 5000`, adding `--disconnected` when the bot check found it not running. Non-empty trimmed output is the label as printed; the hook composes no text. Empty output, a non-zero exit, a thrown error, or a timeout leaves the resting label (`idle` or `disconnected`) as today. The lock label (`◆ factory: ...`) is unchanged and the footer call is not made when a lock of this repo is held.
- A failed `lock.sh status` call in `poll` (non-zero exit or thrown error) skips the footer call and keeps the resting label.
- Update the file's header comment, which describes the idle and disconnected labels.

### Tests (`tests/acceptance/test_drive_end.py`, the file ENG-225 adds; `footer` cases on a temp state dir with fixture logs and boards, run as a subprocess)

Cases are in the criteria. Fixture boards use the template's item shape; a held lock is taken through `lock.sh` with an isolated `XDG_STATE_HOME`, as ENG-225's lock cases do.

### Docs and comments the change makes untrue

Found by search over `docs/`, `commands/`, `hooks/`, `scripts/`, and the tests: `docs/guide.md` (the paragraph that says the hook "reads `◇ factory: idle`" with no manager running, and `disconnected` while the bot is down) now also states what the label shows when a drive stopped or items are open, and that a held lock still takes precedence; `hooks/register.ts` header comment (same description). No test pins the footer text at the base, and no command or agent prose describes it.

### Design and plan the contract change makes untrue

the milestone design (`$PROJECT_DIR/design/M5.md`): the usage block (`footer <FACTORY_DIR>`), the `footer` paragraph (prints a line the hook wraps), and the failure-table rows for a bot not running and a held lock (hook appends the footer line; a failed `lock.sh status` call is not covered). the plan (`$PROJECT_DIR/plans/M5.md`): outline F and Design question 9 (hook composes the label). Each is edited to state `footer <FACTORY_DIR> [--disconnected]` prints the full label or nothing, and that a failed lock status call skips `footer`.

**Out of scope:** the bot's drive-end post (ENG-226); counting queued or answered items; session cost in the footer; a TypeScript test harness; changing the polling interval; a migration (no state file format changes); an allow rule (the hook runs the script directly, no agent calls it).

## Diagrams

Crosses the hook and the script, but only one call and one printed line; no core control loop or state machine changes.

```mermaid
flowchart LR
  HK[hooks/register.ts poll] -->|footer FACTORY_DIR, 5 s| DE[drive-end.py footer]
  DE -->|summarize newest log per project| LOG[reports/drive-*.md]
  DE -->|parse, is_open| Q[projects/*/QUESTIONS.md]
  DE -->|lock.sh status project| LK[manager lock]
  DE -->|full label line or nothing| HK
```

## Acceptance criteria

- [ ] (respec 1) `footer` prints nothing and exits 0 for a state dir with no projects, and for projects whose boards hold no open item and whose newest logs are not stopped; a test fails if it prints `0 open`, a bare separator, or a label with no parts; the same empty output with `--disconnected`.
- [ ] A project whose newest log has `end` `ended` with `class` `stop` prints `<slug> drive stopped`; the same for `cap`, and for an `interrupted` log (no `ended` line, mtime older than 120 s, no live lock). One test row per case; a test fails if any is missed.
- [ ] Projects whose newest log is `yield`, `wait`, `drained`, `nochange`, `none`, `pause` with `running`, or a fresh `running` log print no `drive stopped` part; a test fails if `yield` or a still-running log is reported as stopped.
- [ ] Only the newest log decides: a project with an older `stop` log and a newer log that ended `drained` is not stopped; a test fails if any log of the project is considered.
- [ ] A project with a stopped newest log and a live lock (interactive or `drive-`) held for it prints no part for it; the same project without the lock prints the part. The test fails if the lock is ignored. A failing `lock.sh` call (the test makes it fail) never prints a `drive stopped` part for that project and does not stop the other projects' parts.
- [ ] `<n> open` counts the open items, in total across projects, and excludes queued items and answered items; a board with a mix of open, queued, and answered items gives the count of the open ones only. The test fails if queued or answered items count, or if only one project's board is counted.
- [ ] Two stopped projects and open items print the stopped parts in project name order, then the `open` part last, joined with ` · ` (for example `◇ factory: a drive stopped · b drive stopped · 3 open`); a test fails on any other order or joiner. The same input with `--disconnected` prints `◇ factory: disconnected · a drive stopped · b drive stopped · 3 open`, and a test fails if the prefix is missing, repeated, or present without the flag. Stopped projects with no open items print no `open` part.
- [ ] An unreadable board (a directory in place of `QUESTIONS.md`) and an unreadable log each leave that project out with the reason on stderr and exit 0, and the other projects' parts still print. A missing `projects/` directory and a wrong argument count exit 1 and 2 respectively. The `footer` run writes no file: the boards' bytes are identical before and after.
- [ ] (respec 1) A bare `drive-end.py footer`, `drive-end.py footer a b`, and `drive-end.py footer <dir> --bogus` exit 2 with a usage message; `footer` is no longer an unknown subcommand (ENG-225's test row that expects `footer` to exit 2 is edited to expect the new behavior; every other test keeps its assertions).
- [ ] (respec 1)(respec 2) `hooks/register.ts` calls `footer` only when no lock of this repo is held, passes `--disconnected` exactly when the bot is not running, uses `timeoutMs: 5000`, shows the script's output unchanged when non-empty, and keeps the resting label (`idle` or `disconnected`) on empty output, a non-zero exit, a thrown error, or a timeout; with a lock held it shows the `◆ factory:` label with no footer call; a failed `lock.sh status` call keeps the resting label with no footer call (review checks the file against these cases; the label text itself is tested above).
- [ ] The `docs/guide.md` paragraph on the footer label states what the label shows for a stopped drive and open items, with no match count and no measured value (review reads it).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-15

- Label composition sat in the hook, where only review could check it. It moves into `footer` (`--disconnected` flag, full label printed), covered by test rows.
- Scope, criteria 1, 7, 9, 10, the diagram, and LOC changed; the hook keeps only wiring.
- No branch work exists yet.

## Re-spec 2 - 2026-12-15

- Design and plan still described the hook composing the label, and a failed `lock.sh status` call had no stated behavior.
- Scope now edits the design usage block, `footer` paragraph, failure-table rows, and plan outline F and Design question 9, and states the failed-lock-call rule.
- No branch work exists yet.

## Rework 1 - 2026-12-16 (review)

Source: reports/ENG-227-review-8.md; bounced tip: 0a73fe1d67f559c2e614cb6a09580b72a6197466

### Findings

- Mutation record rows from tests/acceptance/test_drive_end.py:410 are one line late; usage-message assertion at 509 has no break; claim rows exist for only 4 of 15 test names.
- Three same-shape tests (467, 471, 493) should be one subTest table.
- scripts/drive-end.py:200 `open_count` repeats bot/board.py:183.

### Required fixes

- [ ] tests/acceptance/test_drive_end.py:410-509 - Re-record the Mutation checks table at the new tip. Each row gives the item's exact `file:line` from `mutation-items.sh` and the exact line of the assertion that failed (the current rows from 410 on are one line late and some cite blank or non-assertion lines). Add a break for the usage-message assertion at 509: delete `print(USAGE, file=sys.stderr)` at `scripts/drive-end.py:238`. Stderr goes from the usage block to empty, so 509 fails while 508 still passes. Add one claim row per claim in each of the 15 test names, each with its failing assertion line.
- [ ] tests/acceptance/test_drive_end.py:467 - Fold `test_stopped_projects_without_open_items_print_no_open_part` (467), `test_open_items_alone_print_the_open_part_only` (471), and `test_a_project_without_a_log_is_not_stopped` (493) into one `subTest` table test with rows `(name, board, log, flags, expected)`. Each row uses a fresh `projects/` dir, as the 410 rows do. Keep each expected line and record a break per row.
- [ ] scripts/drive-end.py:200 - Replace the hand count with `return boardlib.open_count(boardlib.parse(text))`, reusing `bot/board.py:183` `open_count`.
