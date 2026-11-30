# ENG-200 implementer 5 (Rework 1)

- Ticket ENG-200, branch eng-200-lint-bad-path-argument, tip 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-200-lint-bad-path-argument

The interrupted run's uncommitted edits were right. They were the exact header text and the deleted `assertNotIn("Traceback", ...)`. I kept them, committed them, and ran the mutation breaks the checklist asks for. All eight Required-fixes boxes are ticked in the ticket.

## Files touched
- scripts/ticket-lint.py: header docstring lines 8-10 replaced with the exact text from the checklist.
- tests/acceptance/test_ticket_lint_args.py: deleted the `Traceback` assertion from `assert_rejected`.

## Tests
- `python3 -m unittest test_ticket_lint_args` (from tests/acceptance): 6 tests pass.
- `python3 -m unittest discover -s bot/tests`: 113 tests, OK (36 skipped, discord.py absent).
- I did not run the full acceptance suite. That run belongs to acceptance-test.
- The spec file is the one acceptance spec I edited. Its single-file command is above. A `unittest` module run covers one file.
- No pre-existing tests were edited.
- Bug regression at base: that check was done in the earlier pass and the rework did not change it. I did not re-run it here.

## Doc claims
- scripts/ticket-lint.py header: "Exit 2 is usage. With no path it prints this help to stderr." This is true because `main` prints `__doc__` to stderr and returns 2 when `paths` is empty.
- scripts/ticket-lint.py header: "A flag without its value, or a ticket path or --graph, --invariants, or --repo-md value that is not a readable UTF-8 file (a ticket path may also be a directory), prints one stderr line and no lint output." This is true because `main` prints one stderr line and returns 2 in the `needs a value` branch and in the `checks` loop. The `checks` loop covers paths and the three flag values, and runs before any `lint` call. `unreadable` only lets a directory through for ticket paths.

## Mutation checks
`mutation-items.sh` line: `at 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e 722ddcf212081fb3`. I ran it again at the final tip and the hash is identical.

The breaks ran in the `mutate-ENG-200` scratch checkout, not in the task checkout.

- `tree-record.sh` on the task checkout before and after: both gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing, so the two match.
- The scratch needed no provisioning, since it uses stdlib Python only and the committed state was already in it.
- Each break was reset with a file rewrite, and `git diff --exit-code` was clean afterwards. The scratch was removed.

For rows with several failing lines, the line to read is the assertion in `assert_rejected` (:31-34), named in the "Assertion hit" column. The caller line is the `:47` or `:42` style line in the Item column.

| Item (file:line) | Break (scripts/ticket-lint.py) | Assertion hit |
|---|---|---|
| test_ticket_lint_args.py:31 returncode 2 | `main` returns 1 instead of 2 in the `needs a value` branch (`rc31`) and in the checks-reject path (`rc31b`) | :31 (`1 != 2`) |
| :32 stdout empty | per-path check inside the lint loop instead of before it (`stdout32`): drop `("path", p)` from `checks`, and return 2 in the loop on `unreadable(p, True)` before `lint(p)` | :32 in `test_one_bad_argument_lints_nothing`, whose stdout becomes the bad file's section errors |
| :33 one stderr line | print an extra stderr line in the reject path (`lines33`) | :33 (`2 != 1`) |
| :34 names the path | drop `{arg}` from the `unreadable` messages (`name34`) | :34 (path not found in stderr) |
| :36-37 missing ticket path | drop the path check, so `lint` crashes (`nopath`) | :31 (`1 != 2`, Traceback) |
| :41-42 `--graph` row | skip the `--graph` check (`noGraph`) | :31 |
| :41-42 `--invariants` row | skip the `--invariants` check (`noInv`) | :31 |
| :41-42 `--repo-md` row | skip the `--repo-md` check (`noRepo`) | :31 (`0 != 2`) |
| :46-47 `--graph` row | `--graph` not required to have a value (`nvGraph`) | :31 |
| :46-47 `--invariants` row | `--invariants` not required to have a value (`nvInv`) | :31 |
| :46-47 `--repo-md` row | `--repo-md` not required to have a value (`nvRepo`) | :31 |
| :46-47 `--spec` row | `--spec` row: covered by the `:48` break below | :31 |
| :48 `--spec repo` (one value of two) | `--spec` needs only 1 value (`nvSpec`: `i + 1 >= len(argv)`) | :31 |
| :52 one bad argument | check only `paths[:1]` (`first52`); also the `stdout32` break (the realistic alternative: per-path check) | :31 and :32 |
| :56 non-UTF-8 | remove the `UnicodeDecodeError` handler (`utf56`) | :31 |
| :59 valid ticket file | `unreadable` rejects every non-directory path (`nofile59`) | :59 (`2 != 0`, in `test_valid_inputs_keep_their_results`) |
| :60 directory | `unreadable(arg, False)` for paths, so a directory is opened as a file (`dir60`) | :60 (`2 != 0`) |
| :63 non-ticket file exits 1 | `unreadable` rejects a readable file with no `## ` heading (`nosection63`) | :63 (`2 != 1`) |
| :64 `: section:` in stdout | `Report` output goes to stderr (`stderr64`) | :64 (`': section:' not found in ''`; the exit stays 1) |

The `stdout32` break also trips `:33`. Its first listed failure in `test_one_bad_argument_lints_nothing` is the `:32` assertion, so `:32` is the item's own check.

Two breaks first hit the wrong assertion, so I replaced them:
- `nondir59` hit `:60` instead of `:59`. I replaced it with `nofile59`.
- The `stderr64` break needed its own run, which I did.

## Codegen, build, lint
- Codegen and build are unset in REPO.md.
- Lint is the `py_compile` part over `bot/*.py scripts/*.py tests/acceptance/*.py`, and it passed.
- shellcheck and `bash -n` were not run, since only Python files changed.

## Invariant check
- Merging stays gated: upheld. Nothing touched merge logic, and nothing was pushed.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e
