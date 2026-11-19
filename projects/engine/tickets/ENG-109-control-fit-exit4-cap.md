# ENG-109: Keep control.py exit-4 replies within the 1900-character cap for a long project path

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated (Paths match `scripts/**`; the change adds no `gh` call)
- **Unverified assumptions**: none
- **LOC estimate**: 20 (`scripts/control.py` `waiting` and its callers in `file_item` and `drive`; `fit`'s guarantee)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "scripts/control.py fit: an exit-4 reply exceeds the 1900-char cap" (review follow-up of ENG-100)

## Context

`scripts/control.py` promises that every reply, on every exit, is at most `CAP` (1900) characters. `fit` only cuts the echoed variable text, and the exit-4 tail from `waiting` is a fixed part that is never cut. That tail prints the project dir up to twice (the `drive-loop.sh` command, and the `question-bot.sh start <project>/QUESTIONS.md` command when a board exists). Once the resolved project path is long enough that head, tail and the cut-to-empty text exceed the cap, the reply is over the cap: `fit` has no text left to cut, and for an empty text it still appends `…`, which makes the reply longer. The earlier ticket's rule "the commands are never cut" made this unfixable by cutting, so the rule changes: the commands stay whole whenever they can fit, and a tail that cannot fit is replaced by a shorter one. The existing exit-4 tests use short paths, and the cap tests cut only the echoed text, so no test reaches this case.

## Scope

- `scripts/control.py`: make the exit-4 reply (`file_item` with the item filed, and `drive`, both via `waiting`) fit `CAP` for any project path. When head, tail with the full commands, and the text cut to its minimum fit, nothing changes (same text as today, so the existing exit-4 tests on short paths keep their assertions). When they cannot fit even with the echoed text removed, the tail falls back to a short form that carries no project path: it says the drive request waits and that the drive is started with `drive-loop.sh` from a normal shell on the project dir (and, with a board, names the question bot's `start` command without the path), and that the path is too long to print. Decide the switch in one place so `fit`'s result is never over `CAP`, and fix `fit` so a zero-length text with an over-cap remainder does not add `…`.
- `scripts/control.py` module docstring: the line "stdout is one reply of at most 1900 characters" stays true; add the fallback to the exit-4 description.
- Docs made untrue: none found outside the docstring (`commands/file.md` and `commands/drive.md` give their own `question-bot.sh start "$PROJECT_DIR/QUESTIONS.md"` guidance, which does not quote the script's reply). Re-grep `commands/`, `docs/` for the exit-4 reply wording before finishing.
- Tests in `tests/acceptance/test_control.py`: add the regression test below. Any test that pins the exit-4 reply on a short path keeps its expected value.

**Out of scope:** the request path handling in `main` (another ticket takes it); `status` output (`status_text` has its own cap logic); changing `CAP`; cutting the project path itself; exits 3 and 5 (their text is cut by `fit` already).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Regression test (fails at the base): with a project dir whose resolved path is long enough that the full exit-4 tail cannot fit (nested directories, each under the filesystem name limit), `drive` with no running bot exits 4 and its stdout is at most 1900 characters; the same for `file` with `driveOnAnswer: true` and no running bot, which exits 4 with the item filed (BACKLOG.md holds the full bullet). Run it both with and without a `QUESTIONS.md` in the project, since `waiting` has two forms.
- [ ] Both exit-4 replies in that case still say the drive request waits and how to start the drive, and the request file is still written. A test fails if the fallback drops the request write or prints an empty tail.
- [ ] A path just short of the switch keeps the full commands whole (the `drive-loop.sh <project>` command, and the `question-bot.sh start <project>/QUESTIONS.md` command with a board), and a path just past it takes the fallback; a test fails if the switch is off by one in either direction (reply at most 1900 on both sides, full commands on the short side). The test finds the boundary from the reply length, not a hard-coded path length.
- [ ] `fit` called with head and tail alone over the cap and empty text never returns more than the cap or a lone `…` appended to a still-over reply; covered through the exit-4 case above.
- [ ] Existing exit-4 and cap tests on short paths pass with their assertions unchanged.
- [ ] No INVARIANTS.md regressions

## Open questions

none
