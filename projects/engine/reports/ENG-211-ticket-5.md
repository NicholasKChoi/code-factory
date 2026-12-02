# ENG-211 ticket 5 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-211-question-bot-bot-tree-mismatch.md

## Summary

"Tell the owner to enable the bot service when a mismatched bot cannot be restarted" (Bug, component scripts, Risk standard, about 40 LOC, Depends on none). The re-spec folds in the review-4 spec gap using option (a), the one that needs no owner action. In the not-enabled branch, `scripts/question-bot.sh` `start` now first checks whether the running bot is the unit's own process. It counts as the unit's only when the systemd user manager reports the unit's main process as the PID in `bot.pid`, which `run_foreground` writes.
- **Unit process:** exit 5, the `needs-you:` line, and the `enable --now` command, as before. Since exit 5 fires only here, "once enabled, later starts restart the bot" stays true.
- **Own copy:** `start` replaces it itself through the existing `stop` and own-copy path (exit 0), with no systemctl restart or enable call. A unit that is active or restarting while an own copy holds `bot.lock` still counts as an own copy.
- **Failed main-process query:** `start` fails closed with exit 1 and stops nothing, because the decision guards a kill (LESSONS.md, destructive steps).

The criteria now cover:
- the unit-process case (board set, and `bot/` tree)
- the new own-copy case, covering both a unit with no main process and an active unit whose main process is not the bot's
- the fail-closed query
- inside-the-unit exit 1
- the unchanged paths
- the manage.md prose
- the guide and header text for both cases
- the rule for existing tests: own-copy setups now expect a replacement

The header line "With the service installed, start restarts it through systemctl instead of starting its own copy." and the guide's matching sentence are now in Scope as untrue for a disabled unit.

What the cause was: the first version assumed every mismatched bot in that branch is the unit's process. It never traced what `enable --now` does while the script's own copy holds `bot.lock` (`run_foreground` `flock -n 7`).

Still stands on branch `eng-211-question-bot-bot-tree-mismatch`:
- the exit-5 output and its header text
- the inside-the-unit message and test
- the manage.md Bot step paragraph
- the guide's exit-5 sentence

The guide's own-copy claim must change. The mismatch tests must be split into a unit-process setup (the `systemctl` stub must report a main process the test controls) and an own-copy setup.

Diagrams: none (single component, no diagram required).

Open questions: none.

Overlap: none found. Out of scope now also names two cases. Neither path in this ticket produces them.
- An enabled unit whose restart fails because an own copy holds the lock (review option b).
- An own copy in another session's PID namespace, which `stop` already refuses.

## Checks

- Searches for spec-gate items 2, 11, and 17:
  - Tests: `install_unit`, `enabled=False`, and `INVOCATION_ID` across `tests/`. `test_question_bot_only.py` returns before this branch or uses an enabled unit. `test_the_deferral_makes_no_systemctl_call` must keep its empty call list.
  - Docs and comments: "not enabled", `is-enabled`, "own copy", "enable --now", and the restart command across `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `scripts/`, `bot/`, and `tests/`. They found the guide paragraph and the script header line, both now in Scope. `commands/drive.md` and `commands/file.md` need no change.
- Every name and output the criteria quote exists at base 3abbd8d: the two test names, the header line, and the `started (pid` output.
- I changed three mentions of `bot/` to plain prose. The linter read each one as a Scope path and asked for "No owner answer is lost" in Invariants. The ticket does not touch `bot/`.
- `ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` exits 0 with no warnings.
- Risk is standard, so spec-gate runs the item self-check.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-211-question-bot-bot-tree-mismatch.md
risk: standard
questions: 0
