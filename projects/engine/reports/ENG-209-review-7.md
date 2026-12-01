# ENG-209 review 7

- Ticket: ENG-209 (Bug, risk high). Branch `eng-209-handoff-delete-skips-answered`, tip `446408c00216e85772404454f4e628c4fa78c58e`, one commit on `origin/main` (02c74de). This is a full review, not delta mode: it is the first review of the branch.
- Diff: `git diff origin/main...HEAD`, 6 files: `bot/board.py`, `scripts/retro-gather.sh`, `commands/manage.md`, `docs/guide.md`, `bot/tests/test_board.py`, `tests/acceptance/test_retro_gather.py`.

## Blocking findings

None.

## Acceptance criteria

1. pass. `board.py` `delete <id> --unanswered` checks `item.answer` inside `update`'s lock (`bot/board.py:288`). Raising `Answered` skips the write in `update`, and `main` returns 3 (`bot/board.py:404-406`). Without the flag the behavior is unchanged. `test_delete_unanswered_refuses_an_answered_item` covers all 3 rows. At the base it failed at `test_board.py:326` with "unknown command".
2. pass. The lock-ordering test holds `board.locked` and confirms the child is a blocked `FLOCK` waiter in `/proc/locks`, asserting `waited`, so it cannot pass on a timeout. It writes the answer under the lock and then asserts exit 3 and that the board equals the answered text. The record shows it fails at the base (348), under check-before-lock (348), and under never-checks (348). I traced it myself: under check-before-lock the child still blocks on the flock, so `waited` is True and the exit is 0.
3. pass. Row "otherwise clear" of `test_an_answered_item_is_kept_with_the_answered_reason_whatever_else_holds` uses `assert_keep`, which checks exit 0, a `keep` line, and a byte-identical board. At the base it fails with `clear ... deleted`.
4. pass. In `test_an_answer_landing_after_the_read_keeps_the_item`, the wrapper takes the place of the scratch plugin's `bot/board.py`. Imported as `board` it is the real module; run as a script it records the answer through `board_real.update` before running `main`. The test fails at the base and when `--unanswered` is dropped (970 and 972).
5. pass. Every not-clear row (no retro field, other kind, bad retro value, no transition) asserts the exact `handoff: keep Q5: answered; its answer routes first` line. `handoff_decision` checks the answer first (`scripts/retro-gather.sh:851`). The "answered check only before the clear return" mutation fails each row.
6. pass. These existing tests still pass unchanged: `test_a_retro_handoff_is_kept_while_due_and_deleted_once_covered` and the "board.py delete fails" subtest of `test_errors_exit_1_with_no_handoff_line_and_the_board_unchanged` (an XDG_STATE_HOME blocker gives exit 1, which is not 3, so the script dies 1 with no line). I read the code path at `retro-gather.sh:892-896`.
7. pass. I checked each doc claim against the code:
   - The `board.py` usage header is true: the check runs after the lock is taken and before the write, stderr gets the reason, and the exit is 3.
   - The `retro-gather.sh` header is true for the `clear` line, the `keep` line, exit 1 "other than 3", and "board.py is called only when the item reads as clear".
   - The `manage.md` parenthetical matches `handoff_decision`.
   - The `docs/guide.md` row's "never deletes an answered one" holds for an answer present when the lock is taken.
   - `templates/QUESTIONS.md:31-35` stays true.
8. pass. See Invariants.

## Invariants

- No owner answer is lost (`bot/**`): holds. The guarded delete sees any answer written through `update` (the bot's path) before the lock is taken, and a refusal writes nothing. An answer that arrives after the delete gets `set_answer`'s existing `gone`, which is unchanged. Plain `delete`, used by the manager's routed deletes, is unchanged.
- Rules agree across agents: holds. I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `templates/`, and `README.md` for the handoff delete condition. The only statements are `manage.md:1407-1413`, `docs/guide.md:143`, and `templates/QUESTIONS.md:31-35`, and all agree. `manage.md:731` `$B delete` after routing is untouched and still unguarded, as the ticket scopes.
- Merging stays gated: holds. The diff adds no gh calls.
- Plugin paths stay portable: holds. No path was added to `commands/manage.md`.
- State upgrades are never skipped: not touched. No REPO.md field, state file format, or layout changed; the board.py CLI flag is not a state format.

## Spec checklist

- Contracts: CONTEXT.md Key surfaces says QUESTIONS.md is edited only through `bot/board.py`, and it still is.
- Scope: nothing out of scope is implemented. The other `$B delete` calls are unchanged, and the script does no routing and does not change due or trigger. The ticket has no open questions.
- Naming: `--unanswered`, `Answered`, and `ANSWERED` state intent.
- Engine invariants: as above.

## Mutation record check

- I ran `mutation-items.sh` over `origin/main` and got `at 446408c00216e85772404454f4e628c4fa78c58e bc239bb2d7bdb7ce`. This equals the hash quoted in `ENG-209-implementer-6.md`, and no acceptance-test report exists for this ticket.
- All 21 items the script prints have a row. Each row's failing `file:line` is the item's own assertion, or for a test or row item, an assertion inside it.
- Bug regression at base: recorded. `test_board.py:326` and `:348` fail with "1 != 3 unknown command", and `test_retro_gather.py:970` and `:960` fail with `clear ... deleted` or the not-clear reason. Each is the assertion that names the bug.
- Pre-existing test edit: `assert_keep` gains `return p.stdout` and no assertion changed. The ticket's Existing tests rule allows it.

## Lint and unit

- `commands.lint`: exit 0 (shellcheck present).
- `commands.unit`: Ran 154, OK, skipped=61 (discord.py, a listed tooling gap).
- I ran no acceptance tests (common.md).

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this was skipped.

## UI inspection

Not run. `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- `tests/acceptance/test_retro_gather.py:952-958`: the precedence rows rely on each unanswered item not being clear, and the test asserts that only for the "otherwise clear" row. Three rows are not clear by structure. "milestone with no transition" depends on the DueCase fixture having no M3 transition. The implementer's mutation shows every row fails today, so the rows are live. A later fixture change could quietly make that row a duplicate of the clear case.
- `commands/manage.md:1409` is 155 characters, longer than the paragraph's ~100-column wrap. The file already has 117 lines over 110, so this is cosmetic.
- `bot/board.py:394`: `delete --unanswered Q6` (flag first) takes `--unanswered` as the id and exits 1 "no such item". The usage header gives the flag after the id, so this is acceptable.

## Coverage

- Reviewed: every changed file in full in the diff, plus `bot/board.py` `Item`, `is_open`, `locked`, `update`, `main`, the `HandoffTest` setup and helpers, `templates/QUESTIONS.md`, and the `manage.md` Final summary and Handoffs paragraphs.
- REPO.md Review checklist: I applied Every diff, Engine prompts (manage.md change: no new step, reader, or input), Scripts (usage header vs parsing; the destructive delete fails closed: any board.py exit other than 0 or 3 dies 1; `sys.executable`, so no PATH reliance), and Bot (board edits go through `board.py`, and the delete check is under the same lock as the bot's writes).
- There is no REVIEW.md. LSP was not used: the only changed symbols are `delete` (callers: `main` and the tests; the manager uses the CLI) and `handoff_decision` (one caller).

## Verdict
verdict: APPROVE
tip: 446408c00216e85772404454f4e628c4fa78c58e
