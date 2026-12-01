# ENG-209: Keep an answered retro handoff instead of deleting it unrouted

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: high
  <!-- strongModelTriggers: changes behavior the "No owner answer is lost" invariant guards (a delete that can drop an answer). No criticalPaths entry. -->
- **Invariants**: No owner answer is lost (`bot/**`: the change edits `bot/board.py`, and an answer written before a delete must survive it); Rules agree across agents (`commands/manage.md` states what `handoff` returns); Merging stays gated (`scripts/**`, no PR step touched); Plugin paths stay portable (`commands/manage.md` edited, no absolute path added)
- **Unverified assumptions**: none
- **LOC estimate**: 40 (`bot/board.py` delete command and its guard, `scripts/retro-gather.sh` `handoff` and `handoff_decision`; tests and docs excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "(standalone bug) [follow-up ENG-195] retro-gather.sh `handoff` does not check whether an item was answered"; `reports/ENG-195-*.md`

## Context

`retro-gather.sh handoff` reads the board once, decides the retro handoff is covered, then runs `board.py <QUESTIONS.md> delete <id>`; `handoff_decision` never looks at the item's answer and `board.py` `delete` removes an item whatever it holds, so an owner answer written after the read (or before it) is deleted without being routed. Nothing caught it because the tests only build unanswered items (`board_item` in `tests/acceptance/test_retro_gather.py` ends with an empty `### Answer`), and the read and the delete are two separate board operations with the board lock held only inside the delete.

### Cause

`scripts/retro-gather.sh` `handoff` (check then act across two board operations; `handoff_decision` ignores the answer) and `bot/board.py` `delete` / the `delete` branch of `main` (no guard against an answered item). The same unguarded delete is used by the manager's other `$B delete` calls, which are meant to delete answered items after routing, so the guard must be opt-in.

Docs: `commands/manage.md` Final summary retro handoff paragraph, `docs/guide.md`

## Scope

- `bot/board.py`: give the `delete` command an opt-in refusal of an answered item (a flag on the command, e.g. `--unanswered`; the implementer picks the name). The answered check runs inside the same locked `update` as the removal, so an answer recorded before the lock is taken is seen. A refusal leaves the board file unchanged, writes the reason to stderr, and exits with a code distinct from the existing error exit 1 so a caller can tell "answered" from "failed". "Answered" is the parser's own notion (`Item.answer` non-empty), the one `is_open` uses. Plain `delete <id>` without the flag keeps its behavior. Update the usage header of `board.py` for the flag and its exit code.
- `scripts/retro-gather.sh` `handoff`: an item that is answered when read gets a `handoff: keep <id>: <reason>` line (reason says it is answered and its answer routes first). The answered reason wins over every other keep reason: an item that is answered and also not clear (another kind, no `retro` field, a bad `retro` value, due `yes`, no transition, an undecided due) gets the answered reason, and the board is unchanged and `board.py` is not called, as for any `keep`. The delete is called with the flag so an answer written after the read also ends in `keep` (exit 0, board unchanged) instead of a deletion. Any other `board.py delete` failure keeps exiting 1 with no `handoff:` line. Update the script's header comment (the `clear` and `keep` descriptions and the "board.py is called only on `clear`" statement) to match.
- Docs and comments made untrue by this, to fix: the `handoff` header comment in `scripts/retro-gather.sh`; the usage header of `bot/board.py`; `commands/manage.md` retro handoff paragraph (Final summary step 4), where "an item without a `retro` field, any other handoff, always gets `keep`" omits the answered case; `docs/guide.md` row for `retro-gather.sh handoff` (the `NEXT` table row that says it "keeps or deletes the retro handoff") and, if it names the delete condition, the `board.py` row. Searched `agents/`, `pipelines/`, `references/`, `README.md`, the board template (it only says the manager deletes an answered item, which stays true): no other statement of the delete condition.
- Existing tests: a test of `handoff` or of `board.py delete` that already passes keeps its expected value (they use unanswered items and plain delete); the new cases are added to `tests/acceptance/test_retro_gather.py` (`HandoffTest`) and `bot/tests/test_board.py` (examples of the nearest existing tests).
- Lock-ordering test (`bot/tests/test_board.py`): the test process holds the board lock itself (`board.locked(path)`, same `XDG_STATE_HOME` as the child), starts the guarded CLI `delete` as a subprocess, establishes that the child is waiting on the lock before it writes anything (a bounded wait on an observable sign, for example a blocked `FLOCK` waiter for the child's pid in `/proc/locks`; the implementer picks the sign, and the test asserts it was seen rather than passing on a timeout), then writes an answer for the item straight into the board file while still holding the lock (not through `update`, which would wait on the same lock), releases the lock, and checks the child's result. Without that wait the child may read the board after the answer lands, and a check-before-lock implementation would pass.
- Answer-arrives-late test (`HandoffTest`): `handoff` imports the parser from the `board.py` beside the scripts dir and calls the same file as a subprocess for the delete. The test replaces the `board.py` copy that `HandoffTest.setUp` puts in the scratch plugin's bot dir with a wrapper that stays importable as `board` (it re-exports the real module, copied under another name in the same dir) and, run as a script, first records an answer on the item through the real module's locked write and then runs the real `main` with the arguments the script passed. The answer so lands after `handoff`'s first read and before the delete.

**Out of scope:** making the manager's other `$B delete` calls refuse answered items; routing the answer inside the script; changing `due`, `trigger`, or the clear decision itself.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `board.py` `delete` with the opt-in flag on an answered item leaves the board file byte-identical and exits with the distinct refusal code; on an unanswered item it deletes it and exits 0; without the flag an answered item is still deleted. A `bot/tests/test_board.py` case fails at the base, where the flag is unknown.
- [ ] (respec 1) The answered check happens under the board lock: in the lock-ordering test of Scope (the test holds the lock, the guarded CLI delete is confirmed waiting on it, the answer is written while the lock is held, then the lock is released), the delete exits with the refusal code and the item is still on the board with the answer as written. The test fails at the base (the flag is unknown, so the exit is not the refusal code), under a mutation that reads the board and checks the answer before taking the lock (the item is deleted), and under one that never checks the answer.
- [ ] `retro-gather.sh handoff` on a retro handoff that is otherwise clear (milestone covered) but already answered prints `handoff: keep` for it, exits 0, and leaves the board byte-identical. The test fails at the base, which prints `clear ... deleted`.
- [ ] (respec 1) `retro-gather.sh handoff` on an unanswered clear retro handoff whose answer arrives after the script's first read of the board (the answer-arrives-late test of Scope, with the wrapper in place of the scratch plugin's `board.py` copy) prints `handoff: keep`, exits 0, and the item is still on the board with the wrapper's answer. The test fails at the base and under a mutation that checks the answer only on the first read and calls the delete without the flag, since both delete the item.
- [ ] (respec 1) An item that is both answered and not clear (for example a handoff with no `retro` field) gets `handoff: keep` with the same answered reason as the answered clear case, exits 0, and leaves the board byte-identical. The test fails at the base, which prints the not-clear reason.
- [ ] An unanswered clear retro handoff is still deleted with `handoff: clear <id>: ...; deleted`, and a `board.py delete` failure other than the refusal still exits 1 with no `handoff:` line.
- [ ] Docs and comments named in Scope match the behavior: `commands/manage.md` says an answered handoff gets `keep` and routes as an answer; the `retro-gather.sh` and `board.py` headers describe the flag, the refusal code, and the new `keep` case.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-30

- Underspecified: criterion 2 allowed a sequential test that no check-before-lock mutation can fail, criterion 4 left the late-answer mechanism open, and Scope did not say which reason an answered, not-clear item gets.
- Changed: Scope now states the lock-ordering test (test holds `board.locked`, confirms the CLI delete waits on it, writes the answer under the lock) and the wrapper over the scratch plugin's `board.py` copy (importable as `board`, records an answer then runs the real `main`); the answered reason wins over every other keep reason; criteria 2 and 4 rewritten and a precedence criterion added.
- Branch work: no branch exists; nothing to keep or discard.
