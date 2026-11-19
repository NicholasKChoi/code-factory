# ENG-100 spec-gate report 4

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-100-control-py-file-and-drive.md (risk high, re-spec 1)
Base: origin/main (fetched). Read at origin/main; no dependency; no scratch checkout made.
ticket-lint (`--graph --spec origin/main`): no errors, no warnings.

## Verdict: READY

All three gaps from report 2 are closed:
- Lock test: the concurrent-filing criterion and the held-lock criterion in `bot/tests/test_intake.py` both fail if `add` drops `board.locked` or reads BACKLOG.md before taking it.
- Duplicate rule: it is now per-bullet text equality up to ` (owner via `, with an "existing text only extends the new one" row that appends and exits 0. Exit 5 stdout is the new item's own text, which equals the existing one by the rule.
- Long text: one cap helper cuts only the echoed variable text, with `…`. Criteria cover a long summary and a long holder phase.

## Checks (read at origin/main)

- Grounded scope: `bot/intake.py` (`bullet`, `add`, `KINDS`, `factory_of`), `bot/run.py` `drive_on_answer`, `scripts/lock.sh` (`summary`, `status`), `scripts/drive-loop.sh` key, `scripts/allow.sh`, `tests/acceptance/test_allow_coverage.py` and `fixture.py` (`ScratchCase` env sets `XDG_STATE_HOME`, `TMPDIR`, `CLAUDE_CODE_SESSION_ID`) all exist as described.
- Quoted behavior matches code:
  - `lock.sh summary()` uses `%r` for phase and `.get` for kind, mode, and updated.
  - `status` prints only live locks.
  - `drive-loop.sh` realpaths the project and keys on the first 16 hex of its sha1.
  - A `lock.sh` `mkdir -p` failure under a regular file exits non-zero.
  - `add` writes under `board.locked`, via temp file and `os.replace`, with `BaseException` cleanup.
  - A directory at BACKLOG.md raises `OSError` inside `add`.
- Existing tests: `bot/tests/test_intake.py` pins only the `(owner via Discord, ` prefix and a repeat returning `None`, both kept. `test_discord.py` has no duplicate-text test. The criterion that existing tests pass unchanged holds.
- Invariants: both named, and no criterion contradicts them. `control.py` never calls `gh`.
- Contracts: they match `design/M2.md` (exit table, request file, heartbeat, `intake` names). Question 3 (no `QUESTIONS.md` omits the `question-bot.sh start` line) is a stated narrowing of the design's exit-4 stdout.
- Docs: the `bot/intake.py` docstring is in Scope. The `manage.md` sentence belongs to ENG-103, which depends on ENG-100, so it lands in M2. `bot/run.py` line 8 and `docs/guide.md` still describe Discord filing, which stays true.
- allow.sh: the rule and the header comment are in Scope, with a coverage assertion.
- Risk `high` is right (invariant-adjacent, concurrency, order of operations). Hotspots each name a failing test:
  - lock check before request write;
  - `add` under the lock;
  - duplicate rule;
  - staleness and project match in the bot-serves rule;
  - temp-file cleanup;
  - symlink replace;
  - cap helper cutting only the variable text;
  - lock.sh failure writes nothing.
- No throwaway work: ENG-102 later moves the `run.drive_on_answer` callers, and the ticket leaves `run` untouched on purpose.
- Open questions: none. On merge: `none`.

## Notes (non-blocking)

- `file` has no criterion that an interactive holder does not block it. "No lock check" is in Scope but untested. Consider a table row: `file` under a live interactive lock exits 0 and appends. With `driveOnAnswer: true` the request is still written, and `drive-loop.sh` itself declines when another manager holds the lock.
- Exit-4 stdout quotes `drive-loop.sh <PROJECT_DIR>`. Say whether that is the resolved path. A test with a symlinked `PROJECT_DIR` could otherwise go either way.
- A summary word that starts with `-` (for example `-x`) can trip argparse and exit 2. Edge, but a `--` separator or `parse_intermixed_args` would avoid it. The session and bot callers pass the summary as separate words.
- The duplicate rule for a hand-written bullet with no ` (owner via ` marker compares the whole line. That is sensible but unstated.
- The `state_dir` unset-`XDG_STATE_HOME` test must also override `HOME`, or it creates a directory in the real home.
