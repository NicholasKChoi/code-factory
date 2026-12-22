# ENG-266 ticket author (report 3, re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-266-drive-loop-plugin-updated.md`

## Summary

ENG-266, "drive-loop ends with plugin-updated when a script it calls is gone, and resolves guard hooks and lock calls per use" (scripts, high risk, about 140 business-logic lines, depends on ENG-265, which is integrated). I read the code at origin/main fc5887b (`scripts/drive-loop.sh`, `scripts/plugin.py`, `scripts/drive-end.py`, `bot/run.py` `take_request`/`start_drive`/`drive_end_sweep`, `lock.sh` lease, `test_drive_loop.py` helpers). The re-spec folds in all five gaps from spec-gate report 2, plus its note:

1. **Names called before the start check.** A new preflight runs the same check before the `code-repo.sh` call, so before the `usage-cap.py` validation, the flock, and `acquire`. If a name is missing there, the install is incomplete at start. The loop then writes a stop log (`stopped:` naming the file, `total cost: 0`, `ended`), prints one stderr line, and exits 1. It takes no lock and leaves no request, so drive-end classifies the log as `stop`, `notify: yes`. The checks at loop start and at each iteration top still give `plugin-updated`. Criterion 1 covers the preflight rows. Criterion 2 covers the mid-run rows, plus a name that goes missing during the debounce.
2. **A missing `lock` (or `plugin.py`) at the end.** A failed `release` no longer stops the end path. The renewer stops and the lease lapses within `CODE_FACTORY_LOCK_LEASE` seconds, and the request is still written with exit 0. Criterion 4 now excludes these two rows, and a new criterion 5 covers them.
3. **Restart exec with no failure branch.** The restart now resolves its argv through `script_cmd` before the `exec`. If neither form of `drive-loop` exists, it prints a stderr line, calls `leave_request`, and exits 1. Criterion 9 is new for this.
4. **Own-file check under a relative start.** Every checked path is under the absolute `plugin_root`, and the restart runs from the absolute path. Criterion 10 is new: a loop started by a relative path runs its passes and restarts. This criterion fails at the base, whose `exec` uses the relative path after the `cd`.
5. **Silent restart cycle.** This is bounded by item 1. The bot's restart after a `plugin-updated` end lands at the preflight. If the file is truly gone, that stop pings the owner and leaves no request.
- **The note.** Lock calls may use `python3 plugin.py exec lock ...` (the implementer's choice). `plugin.py` joins the literal-path set because every resolved call goes through it.

The docs sites were extended with the header's exit-code and restart sentences. The search found no other stale docs, matching spec-gate's result. There are now 15 criteria.

## Diagrams

One Mermaid flowchart, grouped into read, act, and record. It was updated to show the preflight branch and the restart-resolution branch.

## Open questions

none

## Overlap with other tickets

- **ENG-307** (draft, drive-loop model) describes ENG-266's end state in its Scope. It says a file missing at loop start ends with `plugin-updated`, with both locks free and a drive request, and that `code-repo` missing at start fails under `set -e`. Both statements are now untrue: a start-time miss is the preflight stop (exit 1, no lock, no request), a `lock`/`plugin.py` end leaves the lease to lapse, and there is a new restart-failure transition (exit 1 with a request). ENG-307 needs a re-spec to the new end state.
- **ENG-309** (draft, the `.py` port) lists the check as "a missing one ends the loop through the yield end path ... both locks released". It needs the same update: the preflight stop, the `lock`/`plugin.py` lease lapse, the restart-failure branch, and `plugin.py` in the list.
- **ENG-269**'s criterion "one with it removed ends the loop with `plugin-updated`" holds only for a removal after the preflight. A removal before start is now the preflight stop. Worth a wording check when ENG-269 is re-read.
- `ticket-lint --graph` printed no warnings. An earlier run's `sibling-overlap` with ENG-282 on `README.md` went away once the Scope stopped naming `README.md`; this ticket does not edit it.

## Out-of-scope finding

- `bot/run.py` `take_request` renames and removes a drive request before `start_drive` calls `plugin_cmd("drive-loop", ...)`. When neither `drive-loop` form exists, that call raises, and the request is consumed with only a log line. This matters only for a broken install, since the answer itself stays on QUESTIONS.md. Evidence: `take_request` takes the request first, then awaits `start_drive`, and `request_loop` logs "drive request failed". This is a possible bot follow-up, not part of this ticket.

## Self-check (risk high)

Spec-gate runs items 1 to 17 for a high-risk ticket. I ran the searches behind items 2, 11, and 17:
- **Tests:** `session_hooks` and the lock-watch tests fall under the Scope rule. `driver_plugin` copies `plugin.py`.
- **Docs:** the sites are listed in Scope item 5.
- **Rule exceptions:** none.

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main` exits 0 with no output. Earlier runs flagged missing invariants, because the Scope named the prompt directories as backticked paths; I reworded those sentences.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-266-drive-loop-plugin-updated.md
risk: high
questions: 0
