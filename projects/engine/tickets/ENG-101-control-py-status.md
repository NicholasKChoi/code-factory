# ENG-101: control.py status

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M2
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (`scripts/**`: `status` makes no `gh` call and never opens, readies, or merges a PR)
- **Unverified assumptions**: the drive log line forms `scripts/drive-loop.sh` writes (`HH:MM pass N: ...`, `HH:MM stopped...`, `HH:MM total cost: <n>`, `HH:MM ended`) are as at base `main`; tests write log fixtures by hand and do not run the loop
- **LOC estimate**: 170 (`scripts/control.py`: one function per section, the trim, the `status` subcommand; business logic only)
- **Depends on**: ENG-100
- **On merge**: none
- **Source**: M2 design (`design/M2.md` Contracts: Status format; Behavior rules for `status`); criterion M2.2 (graph counts, board items, lock holder, plus ready ids and last drive per Owner decision 3 option A); plan `plans/M2-20261118.md` outline B with design questions 2, 3, 5 adopted

## Context

The owner wants one read-only message that says where a project stands, from a phone or a session. This ticket adds the `status` subcommand to `scripts/control.py`, which ENG-100 creates with `file` and `drive`; a later ticket (the bot's `/status`) runs it. `status` runs while a manager works, so it must write nothing and take no manager lock.

## Scope

Code that ENG-100 adds and is not yet integrated is described here as its end state: `scripts/control.py` has an argparse CLI with `PROJECT_DIR` resolved with `realpath` and validated (exit 2, `not a project dir: <path>`), the holder-summary function (takes the parsed `lock.sh status` JSON dict, returns the `lock.sh` `summary()` string), and `file` and `drive` subcommands; `status` is today a usage error (exit 2).

**`scripts/control.py`**: add the `status` subcommand: `python3 control.py <PROJECT_DIR> status`, no other arguments. It reuses ENG-100's `PROJECT_DIR` validation and the holder-summary function; it does not reimplement them. stdout is one message of at most 1900 characters, exit 0 whenever the project dir is valid (a failing source never changes the exit). Lines, in order, per design Status format:

- Heading: `basename` of the resolved `PROJECT_DIR`.
- `Manager`: `bash <plugin>/scripts/lock.sh status <PROJECT_DIR>`; no output line is `Manager: none running`, else `Manager: <holder summary>`.
- `Tasks`: `graph.sh <PROJECT_DIR>/TASK-GRAPH.md list status`, counts per status as `Tasks: <status> <n>, ...`, order `draft spec_ready ready in_progress needs_review reviewed tested in_review awaiting_merge integrated needs_spec rework bounced blocked superseded discarded`, an unknown status after these in alphabetical order, zero counts left out, no rows is `Tasks: none`.
- `Ready`: ids whose status is `ready`, graph order, `Ready: <id>, <id>, ...`, none is `Ready: none`. Tasks and Ready come from the one `graph.sh list status` call (each source is read once).
- `Board`: `board.parse` of `<PROJECT_DIR>/QUESTIONS.md`, state by the rule `board.py list` uses (answered when the item has an answer, else queued when its `queued` field is set, else open). Line `Board: <o> open, <q> queued, <a> answered`, then one line per open item in board order: `<Qn> (<kind>; blocks <blocks>): <question>`, with `; blocks <blocks>` left out when `blocks` is empty. No `QUESTIONS.md` is `Board: none`. A question over 100 characters is cut to 100, the last replaced by `…`. At most 10 open-item lines, then `… and <n> more`.
- `Last drive`: the newest `<PROJECT_DIR>/reports/drive-YYYYMMDD-HHMM.md` by name; none, or no `reports/`, is `Last drive: none`. A log with a line matching `^\d\d:\d\d ended$` is finished: `Last drive: <YYYY-MM-DD HH:MM>, <p> passes, <outcome>, cost $<c>`; without one: `Last drive: <YYYY-MM-DD HH:MM>, running or interrupted (<p> passes so far)`. The date and time come from the file name. `p` counts lines matching `^\d\d:\d\d pass \d+: `. `outcome` is the text after `stopped` on the last line matching `^\d\d:\d\d stopped` with a leading `: ` removed (so the cap line `HH:MM stopped at the N-pass cap` gives `at the N-pass cap`; design question 2), else `drained`. `c` is the value on the `^\d\d:\d\d total cost: ` line, else `-`.
- Trim: when the text is over 1900 characters, drop open-item lines from the end (the `… and <n> more` count follows), then drop Ready ids from the end the same way (`…, and <n> more`). Add a last-resort cut of the whole text to 1900 characters ending in `…`, so a long Manager phase cannot break the cap.
- A source that fails (a script exits non-zero, a file cannot be read or parsed) prints `<Section>: unavailable (<first line of the error>)` for its own line, the other sections still print, and the exit stays 0. Tasks and Ready share one source, so both say `unavailable`. A failing `lock.sh status` is `Manager: unavailable (...)` here, not exit 1 (design question 1: the specific rule for `status` wins; `drive` keeps its exit 1). When the Board source fails, the `Board` line is `unavailable` and no item lines print.
- One function per section, each returning its lines or an `unavailable` line, so a later section is additive. Standard library only; no `gh` call. Reads only: no file is written, no manager lock is taken (`lock.sh status`, not `acquire`).

Update the `control.py` header usage (new in ENG-100) and any comment ENG-100 wrote that says `status` is not yet a subcommand. Tests: every ENG-100 test in `tests/acceptance/test_control.py` (new in ENG-100) that pins `status` as a usage error (exit 2) is edited, since `status` is now valid; any other test keeps its assertions.

**Tests**: `tests/acceptance/test_control.py` (`ScratchCase`; `control.py` as a subprocess with `s.env`; graph rows via `s.add_row`; board from `templates/QUESTIONS.md` copied into `s.project`; held lock via `lock.sh acquire`; drive logs written by hand into `<project>/reports/`). Status cases per the design Criteria map. Read-only check (design question 5): the test runs `lock.sh status <PROJECT_DIR>` once before taking the before-hashes, because a first `lock.sh status` creates the state dir and `manager.mutex`; `control.py` needs no change for this.

**Docs**: `CHANGELOG.md` `## Unreleased` entry. No README or guide change: no front end runs `status` yet (the bot's `/status` ticket documents it).

**Out of scope:** the bot's `/status` command and any `bot/` change; `gh` calls and #39's extra sections; `file` and `drive` behavior; any `lock.sh`, `graph.sh`, `board.py`, or `drive-loop.sh` change; a session command for status.

## Diagrams

```mermaid
flowchart LR
  P["control.py status"] -->|"lock.sh status JSON line, read"| L["manager lock"]
  P -->|"graph.sh list status, read"| G["TASK-GRAPH.md"]
  P -->|"board.parse, read"| Q["QUESTIONS.md"]
  P -->|"newest drive log, read"| R["reports/drive-*.md"]
```

`status` has no act or record phase: it reads each source once, formats, trims, prints.

## Acceptance criteria

- [ ] `status` on a project with unsorted graph statuses, an unknown status, and two `ready` rows prints `Tasks` in the fixed status order with the unknown status last, zero counts left out, and `Ready` listing the two ids in graph order; a graph with no rows prints `Tasks: none` and `Ready: none`. A test fails if the order or the zero-count omission is dropped.
- [ ] `status` with no lock prints `Manager: none running`; with a held lock (interactive via `lock.sh acquire`, and a `drive` lock via `CODE_FACTORY_LOCK_OWNER`) prints `Manager:` followed by exactly the string the holder-summary function produces for that lock, checked against what `lock.sh` prints after `HELD` for the same lock.
- [ ] Board: with open, queued, and answered items the counts and the per-open-item lines are right, a `blocks` field shows `; blocks <ids>` and an empty `blocks` omits it, an item that is both queued and answered counts as answered, and a project with no `QUESTIONS.md` prints `Board: none`. With 12 open items exactly 10 item lines print followed by `… and 2 more`, and a question over 100 characters is cut to 100 ending in `…`.
- [ ] Last drive: with an older finished log and a newer log without `ended`, the newer one is used and prints `running or interrupted` with its pass count; a finished log prints its pass count, outcome, and `cost $<c>` from its total-cost line. Cases that must hold: a `stopped: <reason>` line gives `<reason>`; the cap line `stopped at the N-pass cap` gives `at the N-pass cap`; no `stopped` line gives `drained`; no total-cost line gives `-`; lines such as `pass N hit the usage limit` or `pass N skipped ...` are not counted as passes; no `reports/` and a `reports/` with no `drive-*.md` both give `Last drive: none`. A test fails if the newest log is chosen by anything but name, or if the cap line loses its outcome.
- [ ] Trim: a fixture whose full text is over 1900 characters (many long open items, then many ready ids) prints at most 1900 characters, drops open-item lines before Ready ids, and its `… and <n> more` and `…, and <n> more` counts equal the number actually dropped. A test fails if the dropped count is wrong, or if the output can exceed 1900.
- [ ] Section failure: with `TASK-GRAPH.md` unreadable (`chmod 000`; the test skips when running as root) the process still exits 0, `Tasks` and `Ready` print `unavailable (<first line of the error>)`, and `Manager`, `Board`, and `Last drive` still print. `lock.sh status` failing (state dir uncreatable, for example `XDG_STATE_HOME` under a regular file) prints `Manager: unavailable (...)` and exits 0, while `drive` under the same condition still exits 1. A `QUESTIONS.md` that cannot be read prints `Board: unavailable (...)`.
- [ ] Read-only: the sha1 of every file under `s.factory` and the per-user state dir is equal before and after `status`, with and without a held lock, and the test fails if `status` takes the manager lock (a held interactive lock is still held and unchanged afterward). The test runs `lock.sh status` once before taking the before-hashes.
- [ ] `PROJECT_DIR` given as a symlink to the project prints the resolved project's `basename` heading; a missing dir, a file, and a dir without `TASK-GRAPH.md` exit 2 with `not a project dir: <path>`. `status` with an extra argument exits 2. `file` and `drive` behavior is unchanged: ENG-100's `file` and `drive` tests keep their assertions.
- [ ] Repeating `status` on unchanged state gives identical output except the lock's `updated` value.
- [ ] `lint` (`py_compile`, `bash -n`, `shellcheck`) passes; `commands.unit` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-18 (review)

Findings (reports/ENG-101-review-3.md):
- `tests/acceptance/test_control.py:455-462`: test_last_drive_uses_the_newest_log_by_name cannot fail if the newest log is chosen by mtime.
- `scripts/control.py:23`: header exit-1 line omits that `file` exits 1 when reading PROJECT.md raises OSError (`control.py:135`).

Required fixes:
- [x] In that test, after writing the logs, `os.utime` the `drive-20261118-1000.md` log to an old time and assert the file with the largest mtime is not that log, so sorting by `os.path.getmtime` at `control.py:228` makes it fail.
- [x] Replace the header line verbatim with: `  1  unexpected failure (drive: lock.sh status failed; file or drive: a write raised OSError; file: reading PROJECT.md raised OSError)`
