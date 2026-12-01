# ENG-209 implementer report

- Ticket: ENG-209 (Bug, risk high), Keep an answered retro handoff instead of deleting it unrouted
- Branch: `eng-209-handoff-delete-skips-answered`
- Tip: `446408c00216e85772404454f4e628c4fa78c58e` (one commit on `origin/main` 02c74de)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-209-handoff-delete-skips-answered`
- This is the first pass. No branch existed before, so the own-commit check was skipped (fresh checkout).

## Files touched

- `bot/board.py`: `delete` takes an opt-in `unanswered` argument that raises `Answered` inside the locked `update`. The CLI accepts `delete <id> [--unanswered]` and exits 3 on a refusal. The usage header is updated.
- `scripts/retro-gather.sh`: `handoff_decision` checks for an answer first and returns `ANSWERED` ("answered; its answer routes first"). `handoff` now calls `board.py ... delete <id> --unanswered`, turns board.py exit 3 into `handoff: keep <id>: <ANSWERED>` with exit 0, and keeps exit 1 for any other failure. The header comment is updated.
- `commands/manage.md`: in the retro handoff paragraph (the part Final summary step 4 points to), an answered item now gets `keep` and routes as an answer.
- `docs/guide.md`: the `NEXT` row says `retro-gather.sh handoff` never deletes an answered retro handoff.
- `bot/tests/test_board.py`: new helper `waits_on_flock`, and 2 new tests in `File`.
- `tests/acceptance/test_retro_gather.py`: imports `board` from the plugin `bot/` dir (the `test_control.py` pattern). Adds `answered()`, the `LATE_ANSWER_BOARD` wrapper, and 2 new `HandoffTest` tests. `assert_keep` now returns stdout.

## Tests run

- New unit tests in `bot/tests/test_board.py` (`File`):
  - `test_delete_unanswered_refuses_an_answered_item` has 3 rows:
    - guarded delete of an answered item: exit 3, board byte-identical, id named on stderr
    - guarded delete of an unanswered item: exit 0, the item is gone
    - unguarded delete of an answered item: exit 0, the item is gone
  - `test_delete_unanswered_sees_an_answer_written_while_it_waits_on_the_lock`:
    - The test holds `board.locked(path)` and starts the CLI `delete Q6 --unanswered` as a subprocess.
    - It waits (bounded at 10 s) until `/proc/locks` lists the child's pid as a blocked `FLOCK` waiter (`->` line).
    - It writes the answer straight into the file and releases the lock.
    - It asserts exit 3, that the wait was seen, and that the board equals the answered text.
    - Invariant: the answer check runs under the board lock.
- New acceptance cases in `HandoffTest`:
  - `test_an_answered_item_is_kept_with_the_answered_reason_whatever_else_holds`:
    - First it confirms that the unanswered item reads as clear.
    - Then it checks 5 answered rows: otherwise clear, no retro field, kind other than handoff, retro value not one id, milestone with no transition.
    - Each row prints exactly `handoff: keep Q5: answered; its answer routes first`, exits 0, and leaves the board byte-identical.
  - `test_an_answer_landing_after_the_read_keeps_the_item`:
    - The scratch plugin's `bot/board.py` becomes `board_real.py`, and a wrapper takes its place.
    - The wrapper re-exports `board_real`. Run as a script, it records "Hold the retro" through `board_real.update(set_answer)`, then runs `board_real.main`.
    - The test asserts exit 0, `handoff: keep Q5`, and that Q5 is still on the board with that answer.
- Criterion 6 (an unanswered clear item is still deleted, and a `board.py delete` failure other than the refusal still exits 1 with no line) is covered by the existing `test_a_retro_handoff_is_kept_while_due_and_deleted_once_covered` and `test_errors_exit_1_with_no_handoff_line_and_the_board_unchanged` ("board.py delete fails"). Both pass unchanged.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): Ran 154, OK, skipped=61. The skips are the discord.py tests, listed in `## Tooling gaps`.
- Acceptance spec file I edited, run alone: `bash scripts/run.sh <checkout> "timeout 500 python3 -m unittest discover -s tests/acceptance -p test_retro_gather.py"`. `commands.acceptanceSetup` is empty. Ran 45, OK.

## Pre-existing tests edited

- `tests/acceptance/test_retro_gather.py:HandoffTest.assert_keep`: added `return p.stdout`. No assertion changed. Ticket Scope (Existing tests) says existing handoff tests keep their expected values, and they do.

## Doc claims

- `bot/board.py` usage: "with --unanswered, an item answered when the write lock is taken is refused: the board is left unchanged, the reason goes to stderr, and the exit is 3". Backed by:
  - `bot/board.py:delete` (raises `Answered` before `remove`, inside `update`'s `locked`)
  - `update` (the exception skips the write)
  - `main` (`except Answered` prints to stderr and returns 3)
- `scripts/retro-gather.sh` header, `clear` line: "the item is unanswered ... deleted through `board.py <QUESTIONS.md> delete <id> --unanswered`". Backed by `handoff_decision` (the `item.answer` check comes first) and `handoff` (the subprocess argv).
- Header, `keep` line: "An item answered when read, or answered by the time board.py holds the board lock for the delete (board.py exit 3), gets the reason that it is answered and its answer routes first, whatever else holds." Backed by `handoff_decision` (the first check returns `ANSWERED`) and `handoff` (`p.returncode == 3` prints keep with `ANSWERED`).
- Header: "`board.py delete` failed with an exit other than 3" leads to exit 1. Backed by `handoff`: `die(1, ...)` after the `== 3` branch.
- Header: "board.py is called only when the item reads as clear, and its exit 3 turns that into `keep`". Backed by `handoff`: an early return on `not clear`.
- `commands/manage.md`: "(an answered item, an item without a `retro` field, any other handoff, always gets `keep`; an answered one routes as an answer)". Backed by `retro-gather.sh:handoff_decision`/`handoff` as above. The routing is the paragraph's existing "An owner answer on it still routes".
- `docs/guide.md`: "keeps or deletes the retro handoff and never deletes an answered one". Backed by the read-time check plus the `--unanswered` delete. An answer that arrives after board.py's locked write is a later state, by which point the item no longer exists.

## Pinned outputs

- `handoff: keep Q5: answered; its answer routes first\n`, pinned in `test_an_answered_item_is_kept_with_the_answered_reason_whatever_else_holds`. This is the script's own output line, which the criterion requires to be identical across cases. It is not prompt wording.

## Bug regression at base

- Base: `02c74de83f1d2aafe28c78fdd432813edfe29681` (`origin/main`), scratch `regress-ENG-209` (since removed). I copied in the two test files.
- `cd bot/tests && python3 -m unittest test_board -k unanswered`:
  - `test_board.py:326` [answered, guarded]: `AssertionError: 1 != 3 : unknown command or wrong arguments: delete`
  - `test_board.py:348` (lock-ordering): `AssertionError: 1 != 3 : unknown command or wrong arguments: delete`
- `run.sh <scratch> "timeout 300 python3 -m unittest discover -s tests/acceptance -p test_retro_gather.py -k HandoffTest"`:
  - `test_retro_gather.py:970` (late answer): `handoff: clear Q5: ...; deleted`
  - `:960` via `assert_keep:910` [otherwise clear]: `handoff: clear Q5: ...; deleted`
  - `:960` [no retro field], [kind other than handoff], [retro value not one id], [milestone with no transition]: each prints its not-clear reason instead of the answered one.

## Mutation checks

Run from `at 86b5d7fd09e7f38b56f64a427b44f9dc09802be5 bc239bb2d7bdb7ce`. At the final tip, `at 446408c00216e85772404454f4e628c4fa78c58e bc239bb2d7bdb7ce` has the same hash: no test file changed since. The only later change is a `bot/board.py` usage-header wording, which shifted no break line.

Production line numbers are at the final tip.

| item | break | alternative (stated choice) | failing assertion |
|------|-------|-----------------------------|-------------------|
| test_board.py:315 test refuses | board.py:288 `if unanswered and item.answer:` -> `if False:` | never checks the answer | test_board.py:326 [answered, guarded] |
| test_board.py:322 row "answered, guarded" | board.py:288 -> `if False:` | | test_board.py:326 [answered, guarded] (0 != 3) |
| test_board.py:322 row "unanswered, guarded" | board.py:288 -> `if unanswered:` | | test_board.py:326 [unanswered, guarded] (3 != 0) |
| test_board.py:322 row "answered, unguarded" | board.py:395 `unanswered=len(args) == 2` -> `unanswered=True` | flag always on | test_board.py:326 [answered, unguarded] (3 != 0) |
| test_board.py:316 | board.py:69 `answer` returns `""` | | test_board.py:316 |
| test_board.py:317 | board.py:69 `answer` returns `... or "?"` | | test_board.py:317 |
| test_board.py:326 | board.py:288 -> `if False:` | | test_board.py:326 |
| test_board.py:329 | board.py:406 refusal handler first runs `update(path, lambda b: delete(b, args[0]))` then returns 3 | refuse but still delete | test_board.py:329 |
| test_board.py:330 | board.py:405 message without the id | | test_board.py:330 |
| test_board.py:332 | board.py:290 `board.items.remove(item)` -> `pass` | | test_board.py:332 [unanswered, guarded] |
| test_board.py:334 test lock-ordering (claimed case: answer written while waiting) | board.py:394-395 reads the board unlocked, raises `Answered` if answered, then calls plain locked delete | check before taking the lock (the refuses test passes under it) | test_board.py:348 (0 != 3) |
| test_board.py:334 (criterion: never checks) | board.py:288 -> `if False:` | never checks the answer | test_board.py:348 (0 != 3) |
| test_board.py:343 | board.py:268 `if item.answer == text:` -> `if True:` | | test_board.py:343 |
| test_board.py:348 | board.py:394-395 check before lock (as above) | check before lock | test_board.py:348 |
| test_board.py:349 | board.py:395 raises `Answered` before `update` whenever the flag is given | refuses without waiting on the lock | test_board.py:349 |
| test_board.py:350 | board.py:406 refuse-but-delete (as for :329) | | test_board.py:350 |
| test_retro_gather.py:946 test answered reason | retro-gather.sh:851 + :890 drop the first check and the flag | base behavior | test_retro_gather.py:960 (all 5 rows) |
| test_retro_gather.py:950 | retro-gather.sh:851 `if item.answer:` -> `if True:` | | test_retro_gather.py:950 |
| test_retro_gather.py:959 row "otherwise clear" | retro-gather.sh:851 -> `if False:` and :890 drop `--unanswered` | base behavior | test_retro_gather.py:960 (via assert_keep:910, `clear ... deleted`) |
| test_retro_gather.py:959 row "no retro field" | retro-gather.sh:851 -> `if False:`, answered check moved just before :866 `return True, reason` | answered reason only for an otherwise clear item | test_retro_gather.py:960 [no retro field] |
| test_retro_gather.py:959 row "kind other than handoff" | same as above | same | test_retro_gather.py:960 [kind other than handoff] |
| test_retro_gather.py:959 row "retro value not one id" | same as above | same | test_retro_gather.py:960 [retro value not one id] |
| test_retro_gather.py:959 row "milestone with no transition" | same as above | same | test_retro_gather.py:960 [milestone with no transition] |
| test_retro_gather.py:960 | retro-gather.sh:851 -> `if False:` + check moved before :866 | | test_retro_gather.py:960 |
| test_retro_gather.py:963 test late answer | retro-gather.sh:890 drop `--unanswered` | checks the answer only on the first read, deletes without the flag | test_retro_gather.py:970 |
| test_retro_gather.py:969 | retro-gather.sh:892 `if p.returncode == 3:` -> `if False:` | | test_retro_gather.py:969 (1 != 0) |
| test_retro_gather.py:970 | retro-gather.sh:890 drop `--unanswered` | first-read check only | test_retro_gather.py:970 |
| test_retro_gather.py:972 | retro-gather.sh:890 drop `--unanswered` and :897 prints `keep` | | test_retro_gather.py:972 (None != 'Hold the retro') |

- Where the checks ran: all breaks ran in the `mutate-ENG-209` scratch (`checkout.sh scratch ... mutate-ENG-209 eng-209-handoff-delete-skips-answered eng-209-handoff-delete-skips-answered`). The task checkout was clean, so nothing was copied or committed in the scratch.
- How each break ran: a runner script (`.claude/code-factory/scratch/implementer-ENG-209/mutate.py`) applied each break by exact text replacement and ran the named test. It then ran `git checkout -- <file>` and `git diff --exit-code`.
- Provisioning: none needed. The tests use stdlib Python, and `commands.codegen` is empty.
- `tree-record.sh` before: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (empty status listing). After: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. They match.
- `checkout.sh remove ... mutate-ENG-209` succeeded.

## Codegen, build, lint

- codegen: not set. build: not set.
- lint (`commands.lint`: `bash -n`, `py_compile`, `shellcheck -S warning` with `/usr/bin/shellcheck` present): exit 0, no findings.
- `git diff --stat origin/main` touches only the 6 files above. No tool-made changes to revert.

## Invariant check

- No owner answer is lost (`bot/**`): upheld. The guarded delete checks the answer under the same lock as the removal, and a refusal writes nothing. Plain `delete` is unchanged for the manager's routed deletes.
- Rules agree across agents: `commands/manage.md` now matches the script. No other agent, pipeline, or reference states the delete condition (per the ticket's search). `templates/QUESTIONS.md` still says the manager deletes an answered item after routing, which stays true.
- Merging stays gated: no PR step touched.
- Plugin paths stay portable: no path added to `commands/manage.md`.

## Unverified assumptions added

- None. The lock-ordering test reads the real `/proc/locks`, which is a Linux kernel interface and present on the CI ubuntu runner. Nothing external is faked.

## Out-of-scope findings

- None.

## Verdict
verdict: needs_review
tip: 446408c00216e85772404454f4e628c4fa78c58e
