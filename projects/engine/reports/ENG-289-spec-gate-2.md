# ENG-289 spec-gate report 2

Read at `origin/main` (fetched). No scratch checkout made. `ticket-lint.py`: 0 errors. Its warnings:
- 4 review-only or code-search warnings, on criteria 79, 81, 84, 85. All four are text no test can run, or an implementer-report line, so they are fine.
- Sibling-overlap warnings against ENG-270, 302 to 307. These are hub-file edits (`manage.md`, `upgrade.md`, `test_allow_coverage.py`) and mechanical, so no dependency is needed. ENG-307 (drive-loop model) and ENG-289 both touch `drive-loop.sh` and `test_drive_loop.py`. ENG-309 depends on both, so the order is safe.

Checked and fine:
- Items 1, 3, 5 to 8, 12, 14, 15, 17: grounded in `lock.sh`; Open questions are none.
- `plugin.py` has `script_cmd` at the base. `modelcheck.py` and `models/{allow,checkout}.json` exist.
- `LOCK_READ_TIMEOUT` is at `bot/run.py:59`.
- The owner decision on script names in messages is in the design.
- The wait loop, mutex, hash, and yield file are described accurately against `lock.sh`.
- ENG-269 is not integrated and edits `lock.sh`'s `code-repo` call. It is a stated dependency, so Scope's `code-repo` resolution is read at its tip.

Notes (non-blocking):
- The model test header says the live impl is `lock.py` while `lock.sh` is the origin. After the port, the model test runs `lock.py` against the archived `lock.sh`. Ordering is fine.
- `bot/run.py` has a function named `lock_sh` and `test_discord.py` has `LOCK_SH`. Renaming them is optional; Scope only requires text and stubs to change.

## Spec gaps

- Scope item 3 Tests / Acceptance 79, 83 - the "every test that runs, copies, stubs, or asserts text naming `lock.sh` switches to `lock.py`" rule also matches tests that name `lock.sh` as data about old rules or an archived commit, and the "left as they are" list omits them: `tests/acceptance/test_python_allow_rules_migration.py` (rules built with `w.rule("bash", "lock.sh")`, lines 125, 146, 236 to 317), `tests/acceptance/test_allow.py:299` (asserts the emitted `bash .../lock.sh *` rule form), and `tests/acceptance/test_fixture.py:191-194` (reads `scripts/lock.sh` from `BASE_COMMIT` through `old_scripts`). An implementer following the rule would break them, or guess. Fix: add these three files to the "left as they are" list with the reason (old-rule data and a pinned old commit), and say `test_allow.py:299` stays because the `allow` table emits both forms. [mechanical]
- Scope item 3 Tests (`bot/tests/test_discord.py`) - `test_lock_sh_returns_the_sh_then_the_py_added_beside_it` (line 486) stubs `lock.sh`, then adds `lock.py` beside it, to test the bot's per-launch resolver. The rule "a `lock.sh` stub becomes a `lock.py` stub" would turn it into a test that cannot show the `.sh`-then-`.py` order (`bot/run.py` `lock_sh`/`plugin_cmd`, owned by ENG-265). The ticket does not say whether it stays, is rewritten, or is deleted now that `lock.sh` is gone. Fix: say it stays as written, since it tests the resolver with stub files and is unaffected by the real `lock.sh` deletion, or name the replacement. Also name the other `LOCK_SH` users in that file (lines 38, 48 to 53, 1011, 1065 to 1077), which copy the real `lock.sh` and `code-repo.sh`, and state that they copy `lock.py` and `plugin.py`. [mechanical]
- Acceptance 77 / Scope item 2 (unusable mutex, and a malformed `CODE_FACTORY_LOCK_LEASE`) - Scope says "the exit code and message stay what the `.sh` gives". The `.sh`'s message for `exec 8> <dir>` is bash's own text, with the script path and line number (`lock.sh: line 190: ...: Is a directory`). A `.py` cannot reproduce it. A non-integer `CODE_FACTORY_LEASE` in `acquire` ends in a Python traceback from a stdin heredoc, exit 1, which a `.py` file also cannot match verbatim. The criterion pins only the exit code, so the stderr requirement is unspecified, and the implementer must guess how far to match. Fix: state the rule: exit code 1 matches the `.sh`; stderr need only name the mutex path (and the failing variable for a bad lease) and is not compared byte for byte; the model records the exit code and stdout only for these inputs. [owner]
- On merge / Item 10 - REPO.md `criticalPaths` lists `scripts/lock.sh`; this ticket deletes it. Without an entry for `scripts/lock.py`, the next change to the leases would no longer be high risk or get full gates. `On merge: none` leaves this out. Fix: set On merge to `REPO.md criticalPaths: replace scripts/lock.sh with scripts/lock.py` (or the owner decides which symbols apply). Also say who edits the state file; the PR cannot. [owner]
- Acceptance 74 - "the count of attempts observed from outside is what the `.sh` gave" is a comparison to current behavior with no stated rule. Fix: replace it with the rule, which is one `acquire` subprocess per poll attempt: free lock gives 1 attempt, a timeout of 0 gives 1 attempt, a lock held to the timeout gives one attempt per poll plus the final one at the deadline, and a release mid-wait ends at the next poll. Name how the test counts attempts, for example a stub or spy through `plugin.script_cmd`. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 5 owner=2 mechanical=3
