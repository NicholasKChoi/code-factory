# ENG-100 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-100-control-py-file-and-drive.md

Summary: Feature, component scripts, milestone M2, Risk high, ~190 LOC (control.py ~150, intake ~40),
Depends on none. Adds `scripts/control.py` with `file` and `drive` (exits 0-5, holder summary with
`%r` phase, drive request file, bot-serves rule, lock check before request write), the `bot/intake.py`
additions (`SOURCES`, `source=` on `bullet`/`add`, cross-source duplicate rule, `drive_on_answer`,
`state_dir`, `drive_request_path`, `alive_path`, `ALIVE_STALE`), the `allow.sh` rule, and tests
(`test_control.py`, `test_intake.py`, `test_allow_coverage.py`). Covers M2.3 (file and drive) and M2.1
(exit 3 refusal). Design questions 1 (drive exits 1 on lock.sh failure), 3 (no QUESTIONS.md: exit 4
still, stdout omits `question-bot.sh start`), 4 (no change; listed as an unverified assumption) adopted.
`status` is a usage error (exit 2) until ENG-101.

Diagram: one Mermaid flowchart (crosses components) plus a read/act/record line for `drive`.
Open questions: none. Overlap: `run.drive_on_answer` stays duplicated in `intake` until ENG-102 moves callers (planned).
Lint: `ticket-lint.py --spec` clean (no errors or warnings). Spec-gate items skipped (high risk).
Scratch checkout: none made.
