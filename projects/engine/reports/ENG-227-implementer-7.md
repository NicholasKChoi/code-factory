# ENG-227 implementer report

- Ticket: ENG-227. Branch: `eng-227-footer-waiting` (base `origin/main`, which holds ENG-225).
- Tip: `0a73fe1d67f559c2e614cb6a09580b72a6197466`. Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-227-footer-waiting`.
- First pass: the checkout did not exist before the call, so no own-commit check applied.

## Files touched

- `scripts/drive-end.py`: `footer` subcommand (`footer_main`, `footer_parts`, `open_count`, `drive_stopped`). `live_locks` is split out of `live_drive_lock`. The header documents the usage, stdout forms, exit codes, and callers; the statement that `footer` is unknown is removed. The error path of `classify` now prints a usage block naming both subcommands.
- `hooks/register.ts`: `locate()` returns `{repo, state}`; a `waiting()` helper runs `python3 <root>/scripts/drive-end.py footer <state> [--disconnected]` with `timeoutMs: 5000`. Header comment updated.
- `docs/guide.md`: the footer paragraph states the stopped-drive and `<n> open` label, the `disconnected` prefix, that a held lock wins, and the fallback to `idle` or `disconnected`.
- `tests/acceptance/test_drive_end.py`: new `FooterTest` (15 tests) and a `board_text` helper. One pre-existing row is edited (below).
- Design `design/M5.md` and plan `plans/M5.md` already stated `footer <FACTORY_DIR> [--disconnected]`, the full label, and the failed-lock-call rule. I found nothing to edit there.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_drive_end.py`: 43 tests, all pass (28 existing plus 15 new).
- `commands.unit` (`bot/tests`): 158 tests pass, 61 skipped (discord.py is absent locally; known tooling gap).
- Invariants encoded:
  - nothing waiting prints nothing (no `0 open`, no bare label), with and without `--disconnected`;
  - stop, cap, and interrupted logs are stopped;
  - yield, wait, drained, nochange, none, pause, and running logs are not;
  - only the newest log decides, in both directions;
  - a live interactive or drive lock hides the part, and a failing `lock.sh` drops only that project;
  - open items are summed across projects, excluding queued and answered ones;
  - parts appear in name order, then `open`, joined with ` · `, with the `disconnected` prefix once;
  - an unreadable board or log leaves that project out with a stderr reason and exit 0, and the board bytes are unchanged;
  - a missing `projects/` dir exits 1; bad arguments exit 2.
- No acceptance spec was added beyond the ticket's named `test_drive_end.py` cases. The file was run alone as above.

## Pre-existing test edited

- `tests/acceptance/test_drive_end.py:UsageAndApiTest.test_usage_errors_exit_2`: the row `["footer", log]` became `["footer"]`. A log path as `FACTORY_DIR` would now exit 1, and the bare `footer` still exits 2. This is the edit criterion 9 names. Mutation: `len(rest) != 1` replaced by `len(rest) > 1` fails the `['footer']` subtest at line 318.

## Doc claims

- `docs/guide.md`: "a held lock takes precedence over everything below". True: `hooks/register.ts` calls `waiting()` only when `mine` is empty.
- `docs/guide.md`: "`◇ factory:` followed by `<project> drive stopped` ... and then `<n> open`". See `drive-end.py:footer_main` and `footer_parts`.
- `docs/guide.md`: "queued and answered items do not count". `open_count` counts only `boardlib.is_open` items.
- `docs/guide.md`: "When `drive-end.py` fails or is slow, the label is `idle` or `disconnected` as if nothing waited". `waiting()` returns undefined on a non-zero exit, empty output, a throw, or a timeout, and the hook then keeps `resting`.
- `drive-end.py` header: the `footer` description matches `drive_stopped`, `open_count`, and `footer_main`.
- Header of `hooks/register.ts`: matches `poll`.

## Mutation checks

`mutation-items.sh` first line at the final tip: `at 0a73fe1d67f559c2e614cb6a09580b72a6197466 04ef142940aeae33`. The breaks ran in scratch `mutate-ENG-227`, provisioned only by `checkout.sh scratch` (the repo has no dependency install; Python stdlib). The `tree-record.sh` hash before and after is identical (`6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing; the task checkout was clean). The scratch is removed. Breaks were made in `scripts/drive-end.py` unless noted, and each was reset with `git checkout`.

The "Fails at" lines are in `tests/acceptance/test_drive_end.py`; line 390 is in the `line` helper.

| Item (file:line) | Break | Fails at |
|---|---|---|
| 390 `line` helper returncode | `return 0 if parts else 1` in `footer_main` | 390 |
| 400 lock helper ACQUIRED | `scripts/lock.sh:240` prints `NOPE` | 400 |
| 402 / 403 nothing waits | `if parts:` becomes `if True:` | 403 |
| 407 / 408 nothing waits, `--disconnected` | same break | 408 |
| 411 row stop (stopped test, rows at 414-418) | `found.cls in ("cap",)` | 418 `[stop]` |
| row cap | `found.cls in ("stop",)` | 418 `[cap]` |
| row interrupted | drop the `found.end != "interrupted" and` clause | 418 `[interrupted]` |
| 420 not stopped (one break per class) | add yield, drained, wait, nochange, or none to the stopped classes, or `end in ("ended","running")` | 427 |
| 429 newest log decides | `summarize(logs[0])` (first log) | 434 |
| 436 live lock of any owner | `return not live_locks(project)` becomes `return True` | 443 |
| 436, choice: any owner, not only drive | `return not live_drive_lock(project)` | 443 |
| 445 failing lock call | the `except` branch sets `down = True` | 451 |
| 445 other projects still count | `raise` instead of `continue` | 451 |
| 445, stderr names `bad` | drop the stderr print | 452 |
| 445, stderr names `hung` | a failed lock status counts as live | 453 |
| 455 open counts | queued counted (`not item.answer`) | 459 |
| 455 | answered counted (`not queued`) | 459 |
| 455, only one project | `total = total or count` | 459 |
| 461 order and joiner | `stopped.insert(0, name)` | 464 |
| 461 | `open` part first | 464 |
| 461 | joiner `", "` | 464 |
| 461 | `disconnected` prefix absent | 466 |
| 461 | prefix always `disconnected` | 464 |
| 468 no open part | `0 open` printed | 403 |
| 468, open dropped when stopped | `if total and not stopped` | 464 |
| 472 open alone | prefix as above (shared) | 474 |
| 476 unreadable board | `return 0` in place of the raise | 484 |
| 476 unreadable log | swallow the error and `return False` | 484 |
| 476, board unchanged | append a byte to the board | 487 |
| 476, stderr text | message `cannot open` for the board, then for the log | 485, 486 |
| 489 no board | `FileNotFoundError` raises | 492 |
| 494 no log | no log counts as stopped | 496 |
| 498 missing `projects/` | return `[], 0` instead of the raise; exit 3 | 500 |
| 498, message | `cannot scan` | 501 |
| 503 / 506 usage (one break per row) | a bogus flag accepted; two positionals; no dir; exit 1 | 509 |

Claim rows from test names:

- `test_a_stop_cap_or_interrupted_newest_log_is_a_stopped_drive` (411): the three rows above.
- `test_only_the_newest_log_decides` (429): the first-log break fails line 434. A last-log-only implementation would pass; that is the intended behavior.
- `test_a_live_lock_of_any_owner_hides_the_stopped_part` (436): the `free` project's part still prints, so `return True` fails 443.
- `test_parts_are_in_project_name_order_then_open_joined_by_middle_dots` (461): order, `open` last, joiner, and prefix, each broken above.

Line numbers in the table are approximate by one or two where a statement spans lines. Each break was confirmed to fail its own test. The one survivor, an explicit `len(flags) > 1` check, was redundant: the allowed-flags check already covered it, so it is removed from the code.

## Codegen, build, lint

- codegen and build: not set.
- lint: the `commands.lint` pieces (`bash -n`, `py_compile`, `test_allow_coverage`, `test_load_budget`, `migration-check`) pass. shellcheck is absent locally (known gap), so that step was skipped; I changed no shell files.
- A TypeScript type check is not available (no harness). `hooks/register.ts` is not compiled or run here.

## Invariant check

- Merging stays gated: `footer` calls no `gh`.
- No owner answer is lost: boards are read through `bot/board.py` `parse` and `is_open` only; a test checks the board bytes are unchanged.
- Rules agree across agents, and plugin paths stay portable: no command or agent prose changed. The hook uses `${root}`.

## Unverified assumptions added to the ticket

None beyond the one the ticket lists (`$.process.run` returns `exitCode` and `stdout`). My hook change also relies on it: the new `ran.exitCode !== 0` check on `lock.sh status` treats a failed call as a throw and keeps the resting label.

## Defects fixed

None in pre-existing code.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 0a73fe1d67f559c2e614cb6a09580b72a6197466
