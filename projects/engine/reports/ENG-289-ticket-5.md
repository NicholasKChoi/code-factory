# ENG-289 ticket report 5 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-289-port-lock.md

## Summary

ENG-289, "Port lock.sh to lock.py" (component scripts, M7, Feature, risk high, about 300 business-logic lines, depends on ENG-264, 266, 268, 269). I re-specced it against the five gaps in `reports/ENG-289-spec-gate-2.md` and the owner answers Q228 and Q229. Code was read at `origin/main` after a fetch, with no scratch checkout. The criteria cover:
- the model test
- output parity
- the `--wait` attempt rule
- flock exclusion against the archived `.sh` and a direct flock
- state-file compatibility
- unusable-mutex and bad-lease errors
- the code-repo subprocess
- callers and messages
- the drive loop
- running with `lock.py` only
- the tests left as they are

What changed:
- Gap 1 [mechanical]: The tests that stay as they are now also list `test_python_allow_rules_migration.py` (old-rule data), `test_allow.py`'s emitted `bash .../lock.sh *` rule (the allow table emits both forms), and `test_fixture.py`'s `BASE_COMMIT` read (a pinned commit). A new (respec 1) criterion says these tests pass unchanged after the delete.
- Gap 2 [mechanical]: `test_discord.py`'s resolver case `test_lock_sh_returns_the_sh_then_the_py_added_beside_it` stays as written, because it uses stub files. The other users are named: the `LOCK_SH` constant, `scripts_dir`, the holder runner, and the `lock-stub` case. They copy and run `lock.py` plus `plugin.py`, and the `code-repo` script in whichever form exists.
- Gap 3 / Q228 A: a new Scope item 2 bullet says that for errors the `.sh` got from bash or a traceback (an unusable mutex, a non-integer `CODE_FACTORY_LOCK_LEASE`), the exit code and stdout match the `.sh`. Stderr is `lock.py`'s own and names the mutex path or the bad variable. No test compares error text, and the model records only exit code and stdout. The unusable-mutex criterion and the output-parity criterion are rewritten to match (respec 1). I kept the existing `assertIn("manager.mutex", stderr)` check in `test_other_acquire_exit_stops_the_wait`. It only checks that the path is named, which the answer requires, and does not compare against the `.sh` text. If the owner meant "no stderr assertion at all", that check is the one to drop.
- Gap 4 / Q229 A: On merge is now `REPO.md criticalPaths: replace the scripts/lock.sh entry with scripts/lock.py (same why)`. The manager applies it.
- Gap 5 [mechanical]: Scope item 2 now states the attempt rule from the `.sh` header and loop. The `--wait` criterion lists the counts as rules, including that a run skipping the final attempt at the deadline fails the deadline case. Scope item 3 replaces `test_lock.py` `count_attempts`: its `bash` PATH spy cannot see attempts launched through the absolute `sys.executable` path that `plugin.script_cmd` uses. The new counter observes each `lock.py acquire` process from outside the waiter, for example with a `sitecustomize` on `PYTHONPATH`.
- Fixed in passing: the suite runner is named `scripts/test-parallel.py` (the `.sh` does not exist at the base). I also added the "new file" marker to two Scope lines the lint flagged.

Diagrams: the existing callers-to-`lock.py` flowchart is kept unchanged.

Open questions: none. Q228 and Q229 are answered and folded in.

Overlap: none of this ticket's work is thrown away by another ticket. Two kinds of ticket-lint warnings remain:
- `sibling-overlap` with ENG-270, 275 to 307: these are hub-file edits (`manage.md`, `upgrade.md`, `allow.py` mentions, `plugin.py` mentions, test files) that each change different lines. spec-gate 2 judged them mechanical. ENG-307 and this ticket both touch `drive-loop.sh` and `test_drive_loop.py`, and ENG-309 depends on both. The overlap with `test_allow.py` and `test_python_allow_rules_migration.py` comes from this re-spec, but this ticket names them only to leave them unedited, so no dependency is needed.
- `review-only` and `code-search` warnings on criteria at lines 81, 83, 87, 88: these cover prompt and doc wording, the docstring, and the implementer-report line, none of which a test can run. spec-gate 2 accepted the same set.

ticket-lint (`--graph --spec /home/choin/git/code-factory origin/main`): exit 0, 0 errors.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-289-port-lock.md
risk: high
questions: 0
