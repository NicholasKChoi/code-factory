# ENG-309 ticket report (re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-309-port-drive-loop.md`

## Summary

ENG-309, "Port drive-loop.sh to drive-loop.py (the last port)". Component scripts, M7 Feature, risk high, about 700 business-logic lines (one state machine, under the 800 ceiling). It depends on ENG-264 to 271, 289 to 293, 307, and 308. This re-spec answers spec-gate-2's two gaps and its notes. Code was read at origin/main `c4a1099`.

- **Gap 1 (untagged), Unverified assumptions.** I re-read the `.sh`'s `summarize`, `unfinished_agents`, `limit_reset`, and `claude plugin list --json` parsing. I also read the `test_drive_loop.py` session stub and `test_run_pass.py` `LIMIT_TEXT`. Unverified assumptions now names three things the tests only fake:
  - the stream-json event shapes and fields the loop reads;
  - the usage-limit text form, and the fact that it is grepped from the raw stream text;
  - the `plugin list --json` shape.
- **The cause sat under more than the assumptions list:**
  - **The comma form is not parsed.** Scope claimed the shell accepted `resets Dec 21, 3pm`. GNU `date -d` rejects that form (`invalid date ‘Dec 21, 3pm’`), so the shell waits an hour for it.
  - **The pointer to existing limit cases was wrong.** Scope pointed at `test_drive_loop.py` limit cases, but at the base those only set the pass driver's `limit:` epoch. No session reset-text case exists.
  - **What changed in Scope.** The `limit_reset` bullet now states the raw-text patterns and the outcome the port keeps for each form.
  - **What changed in the criterion.** The reset-text criterion is now a table that runs on both impls (12-hour time, minutes, month-day with and without a comma, a parenthesized zone, unparseable text, a past time). Each row asserts which branch it exercises, and the port's logged wait must equal the archived `.sh`'s.
- **Gap 2 (mechanical), restart.** The restart criterion now requires the manager lock to be free when the second run starts, with an exec-before-release mutation that must fail.
- **Spec-gate notes, also folded in:**
  - one table row per signal (SIGTERM, SIGHUP, SIGINT);
  - Scope item 4 now names `test_drive_end.py` (the comment), `test_plugin_callers.py` (keeps its assertions), `modelcheck.py` (ENG-307's), and `scripts/lock.sh` (ENG-289's) as example sites.

**Search check.** I re-ran the search at the base for files naming `drive-loop.sh` (excluding `migrations/`). Every hit is covered by Scope item 4's rule or its examples. Scope's `templates/REPO.md` and `scripts/run-pass.py` mention "drive-loop" without `.sh`, so the rule needs no edit there (spec-gate noted the same).

## Diagrams

The existing read/act/record flowchart of the control loop is unchanged.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main` printed no errors and two warnings. Both stand:

- **`sibling-overlap` with ENG-312.** `docs/guide.md` is a REPO.md `hubFiles` entry, so the ticket stage adds no Depends on for it. ENG-312 edits only the guide's "Where state lives" section, while ENG-309 edits the flow-diagram node, the by-hand run line, and the Lean bullet. Any conflict is mechanical text at merge.
- **`loc` 700 > ~400.** The LOC estimate explains why this stays one unit (one state machine whose model must pass on one file). It is under 800. Spec-gate accepted it.

## Open questions

none

## Overlap

No overlap beyond the ENG-312 hub-file note above. ENG-307 (`needs_spec`) and ENG-308 (`draft`) are both in Depends on.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-309-port-drive-loop.md
risk: high
questions: 0
