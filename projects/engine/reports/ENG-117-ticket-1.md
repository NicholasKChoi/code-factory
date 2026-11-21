# ENG-117 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-117-lock-sh-wait.md

Summary: "Add `lock.sh wait` so an interactive mode can wait for a held manager lock". Type Chore, Milestone none, component scripts, Risk high (`scripts/lock.sh` is a `criticalPaths` file), about 40 lines of business logic, Depends on none, On merge none. Scope: `lock.sh wait <PROJECT_DIR> <mode> [timeout-seconds]`, a loop outside the `flock` section that re-runs `acquire` per poll, so no mutex is held while sleeping. It exits 0 with `ACQUIRED`, or 3 with the last `HELD` line on timeout. It exits 2 on usage errors. It never uses `--force`. Also covered: manage.md Manager lock (interactive wait offer on `HELD`; `claude -p` still stops), docs/guide.md subcommand list, CHANGELOG bullet, and `tests/acceptance/test_lock.py` cases. Criteria cover live-holder refusal, release mid-wait, lease lapse mid-wait, timeout 0, no mutex held during the sleep, same-owner re-entry, usage errors, drive owner, and existing tests unchanged.

Diagram: one flowchart of the wait loop. Open questions: none. The default timeout and the poll-interval env name are left to the implementer, with the ticket requiring the default stay under the 10 minute Bash limit and the header to document both. The BACKLOG form had no `<mode>`, but `acquire` needs one, so `wait` takes it.

Overlap: CHANGELOG.md is also edited by ENG-116. No dependency, since each ticket only adds a bullet. No overlap with ENG-114 or ENG-115.

Lint: `ticket-lint.py` with `--graph` and `--spec` exited 0 with no output. No scratch checkout was made. Risk is high, so the spec-gate checklist is not run here.
