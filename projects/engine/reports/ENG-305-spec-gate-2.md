# ENG-305 spec-gate report

Ticket: tickets/ENG-305-port-question-bot.md (Feature, M7, risk high, ~380 LOC). I read `origin/main`: `scripts/question-bot.sh`, the five `test_question_bot_*` files, `test_plugin_callers.py`, `test_control.py`, `scripts/control.py`, and `git grep question-bot.sh`. Dependencies ENG-264, ENG-266, and ENG-268 are integrated in the graph.

## Checks that pass

- **Grounded scope (1):** every named existing file and function exists. The `git grep` for `question-bot.sh` outside `migrations/` finds exactly the sites Scope lists, and no other doc or test names it:
  - `bot/run.py`, `commands/drive.md`, `commands/file.md`, `commands/upgrade.md`, `docs/guide.md`, `references/manage/questions.md`, `scripts/control.py`;
  - `test_allow_coverage.py`, `test_control.py`, and the five `test_question_bot_*` files.
- **Docs (11):** no stale doc is left out.
- **Tests that depend on the change (2):**
  - `test_plugin_callers.py` builds its own fake plugin, so it is unaffected.
  - `test_control.py` asserts by substring, so the stated edit is enough.
  - `test_question_bot_pid.py`'s `tr` shim does nothing once no `tr` pipeline remains, so that case can no longer fail; the "assertions unchanged" rule keeps it. Note only.
- **Contracts, decisions, and open questions (3, 5, 8):** the unit-rewrite rows match design M7 lines 217-220. The ticket makes one deliberate departure: the unreachable-systemctl line prints an `install-service` command, not "as today". It is stated explicitly and justified, because the old `restart` line would fail on a dead `ExecStart`.
- **Other items:** Risk is high and its reasons are right (items 10, 16 apply). `On merge: none` is right, since no factory-used command or doc is added. There is no new exception clause against a rule stated elsewhere (item 17), no schema input (item 12), no throwaway overlap (item 14), and unverified assumptions are listed (item 15).

## Notes

- Lint reports "`question-bot.py` does not exist at origin/main" at ticket lines 33, 39 and 43. Item 3 already says the file is new; the lint hits are not blockers.
- The `sibling-overlap` warnings are hub files, which the ticket report already explains.
- The model's "wrapper loses the lock" transition has to run against the archived `.sh` and `.py` alike, so it needs a hook both reach between `start`'s running check and the wrapper's `flock`. The `.sh` has a `setsid` shim, but the `.py` has no equivalent. Both run `ensure_venv` there, so a stub `uv` or `python3 -m venv` that starts the holder bot would reach both. The implementer should pick one mechanism for the model and the `LostLockCase` rewrite.
- A hidden wrapper subcommand in `question-bot.py` would make the unknown-subcommand and argument space differ from the `.sh`'s. The model's bad-arguments transition would catch that, so the implementer should avoid it (for example by forking the wrapper in-process).
- Scope says "nine subcommands" in the LOC estimate but lists seven. Trivial.

## Spec gaps

- Acceptance criteria (the four systemd rows) - the criteria test only the rewrite on a plain `start`, with a running bot absent. Scope also states three cases no criterion covers: `start` inside the unit (`INVOCATION_ID` set) never rewrites; `forget` with boards left rewrites; and the rewrite runs before the already-running check, so a running bot with a matching signature still gets the stale unit rewritten. An implementer could place the rewrite after the running check, or skip it on `forget`, and no test would fail - an untested decision on the unit file, which a revert does not undo for the user's unit - proposed fix: add one criterion each for those three cases, each its own test, as the four rows are - exact fix: add a criterion with (a) a stale unit plus `INVOCATION_ID` set leaves the file byte-identical with no `daemon-reload`; (b) `forget` of one board with another left rewrites the stale unit; (c) a running bot with a matching signature plus a stale unit and a reachable stub is rewritten, with `daemon-reload` recorded, and `start` prints `running`. [mechanical]
- Scope 4 - it says the rewrite runs "before the already-running check" at every `start` that reaches the start path, and excludes a "usage or board error". It does not say whether a stale unit is rewritten when `start --only` is refused because a unit is installed (exit 1), or when the call fails for missing settings or no registered boards (the `.sh` exits 1 in `boards_list` before either). The implementer must guess the order of these exits against the rewrite - proposed fix: state for each of the three exits (`--only` refusal, no settings, no boards) whether the unit is rewritten first, and add the matching criterion; the least surprising rule is that none of them rewrites, because none starts the bot.
- Acceptance criteria (`run`) - the `run` transition is only said to run in the foreground and to exit 1 while another bot holds the lock. The `.sh` held the lock past `exec` (fd 7 stays open). A Python `os.execv` closes a descriptor that is not inheritable, which would release `bot.lock` while the bot runs and let a second bot start. No test catches that, and it is the failure the service exists to prevent - exact fix: add a criterion that while a `run`'s bot is running, `bot.lock` is held (a second `start` or `run` sees it running, and `status` does not print `not running`). [mechanical]
- Acceptance criteria (wrapper) - Scope says the bot child holds the lock descriptor too, as in the `.sh`, so a bot outlives a dead wrapper without a second bot starting. No criterion pins it. A `pass_fds` omission or a close-on-exec descriptor passes every listed test while the lock frees the moment the wrapper dies - exact fix: add a criterion that after the wrapper alone (not its group) is killed, `bot.lock` stays held for as long as the bot child lives, and a second `start` does not start a second bot. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 4 owner=0 mechanical=3
