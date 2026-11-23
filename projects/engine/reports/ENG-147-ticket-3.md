# ENG-147 ticket author report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-147-bot-pid-sigpipe-under-pipefail.md (Bug, scripts, Risk standard, ~15 LOC, no dependencies, lint clean).

Summary: fixes `bot_pid` in scripts/question-bot.sh (drop `tr | grep -q` under pipefail; match the file directly). Audit of scripts/ found two more pipes into `grep -q` with the same defect: `head -5 "$f" | grep -q` in scripts/state-version.sh (required vs optional migration) and scripts/upgrade-plan.sh (`unattended: no`); both are in Scope. Here-string uses are unaffected.

Tests: deterministic, no wording assertions. A shim for the producer (`tr` or `head`) on PATH writes the match, waits, then writes more, so the old pipeline fails every time at the base; plus negative cases for `bot_pid` (non-numeric, missing, dead, non-bot cmdline). Four criteria plus the invariants line.

Diagrams: none (single component). Docs: `docs/guide.md` question bot section, no change needed. Open questions: none. Overlap with other tickets: none checked beyond ENG-147-ticket-1 (no ticket was written there).

Invariants listed: State upgrades are never skipped, Merging stays gated, No owner answer is lost (lint required it because of the `bot/run.py` text; bot not changed).

Low-risk spec-check items: not applicable (Risk standard; spec-gate runs).
