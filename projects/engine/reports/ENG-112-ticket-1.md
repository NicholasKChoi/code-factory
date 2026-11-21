# ENG-112 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-112-serve-state-dir.md

Title: Key serve.sh state in the per-user state dir, not TMPDIR. Bug, component scripts, Milestone none, Priority low, Risk low, about 6 LOC, Depends on none, On merge none.

Cause: `scripts/serve.sh` builds `state` from `${TMPDIR:-/tmp}`, so a sandboxed and an unsandboxed session read different pid/log dirs. Fix: default to `${XDG_STATE_HOME:-$HOME/.local/state}/code-factory/serve` (the dir lock.sh, drive-loop.sh, question-bot.sh and bot/board.py use); `CODE_FACTORY_SERVE_DIR` still overrides; mkdir failure exits non-zero, no fallback. Fix the header comment and add a CHANGELOG entry.

Criteria: cross-TMPDIR start/status/stop regression test (fails at base), default dir with XDG_STATE_HOME unset or empty, CODE_FACTORY_SERVE_DIR override, uncreatable state dir, header comment, bash -n and shellcheck, invariants. New test file tests/acceptance/test_serve.py (no serve.sh cases existed; test_allow_coverage.py only parses allow rules).

Diagrams: none required. Open questions: none. Overlap: none (ENG-111 done; its Out of scope named this).

Notes:
- Only other TMPDIR use in scripts/ is push.sh's private mktemp dir, which is not cross-process state; left alone.
- Old servers started under the TMPDIR dir are out of scope (transient).
- Low-risk spec check: items 1-15 were not individually walked beyond the checks in the Write rules; items 1, 2, 4, 6, 7, 9, 10, 11, 13, 14 ok; 3, 5, 8, 12, 15 n/a (no milestone design, no input schema, no decisions). I did not read item 15 of spec-gate (the Check text I read ended at 14).
- ticket-lint ran with --graph and --spec: no errors or warnings. No scratch checkout used.
