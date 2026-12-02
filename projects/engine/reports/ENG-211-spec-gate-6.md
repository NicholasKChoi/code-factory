# ENG-211 spec-gate report 6

Ticket-lint: exit 0, no errors or warnings. Read at origin/main (no Depends-on).

## Checks

- Grounded scope: `start` (lines 143-200), the not-enabled branch at 171-173, the `show-environment` exit-4 probe, `bot_pid`, `stop`, `run_foreground` (writes `bot.pid` as `$$` then `exec`s python, so `bot/run.py` is in cmdline), the two named tests, the `STUB` (answers only show-environment, is-enabled, start, restart), `docs/guide.md` ~410, and manage.md `normal-shell:` handling all exist as described.
- Re-spec: the own-copy versus unit-process split matches the code. An own copy holds `bot.lock`, so an enabled unit's `run_foreground` would fail on it; replacing via `stop` plus a new own copy is the existing no-unit path. Fail-closed on a failed query follows the destructive-step rule.
- Tests: the only tests reaching the branch are the two named ones and the inside-the-unit test. `test_question_bot_only.py:240,243` use `enabled=False` but hit the `--only` refusal that returns first. `test_usage_is_the_whole_header_comment` follows the header, so the header edit does not break it.
- Criteria: each has an observable outcome (exit code, stdout line, no systemctl call, unchanged pid and signature files). Criteria 1, 3 and 4 fail at the base. The prose criteria (7, 8) are on text no test runs.
- Docs: the guide paragraph and the header line are both in Scope. drive.md and file.md already show a non-zero exit's message. No other stale statement found.
- Risk standard: no criticalPaths or strongModelTriggers hit.

## Notes (non-blocking)

- Exit code 5 is only "suggested". Pin 5 so the header, manage.md and the guide name one number.
- The unit main-process query is not named (for example `systemctl --user show -p MainPID --value`, with 0 or empty meaning no main process). It is listed under Unverified assumptions, so the implementer's choice is acceptable. The stub must follow whatever command it picks.
- A disabled unit started by hand with `Restart=always` retries every 10 s. After `stop` frees the lock, the unit's retry can win it before the new own copy. The copy's `flock -n` then exits 0 quietly and `start` may report started. The same window exists at the base, so it is not a gap here.
- The manage.md Handoffs list of Needs-you item kinds (~line 1388) could name the enable command for consistency. It is covered already, since Handoffs files everything under Needs you.
- `forget` with boards left calls `start`, so it can also exit 5. Keep the header and guide wording for `forget` true.

## Verdict
verdict: READY
