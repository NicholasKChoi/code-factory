# ENG-286 review 11 (delta, rework 2)

Branch eng-286-port-locate, tip b50ed71a339a5376d04edb2ff547ce8216a84814, base origin/main (9ce9418). Scratch: worktrees/review-eng-286-port-locate.

The branch was rebased since the approved tip bb87e86 (old base 5351180, new base 9ce9418). How I isolated the delta:

- `git range-diff 5351180..bb87e86 origin/main..57bbad7`: the comment fix commit is identical (`=`). The port commit differs only in the context of the `test_allow_coverage.py` hunk near line 224. Main moved the `question-bot` assertion out of the per-interpreter loop. The port still removes the loop's `base[f"locate.{ext}"]` line and adds `self.assertEqual(base["locate.py"], [Rule("python3", None, False)])` after the loop. That is the same assertion review-6 accepted. The approved port is intact.
- `git diff 57bbad7 b50ed71`: the new commit touches only `tests/acceptance/test_drive_end.py` (+11/-3) and `tests/acceptance/test_stale_body_port.py` (+4/-3).

## Delta read

- test_drive_end.py:144-158: `load_module_at(case, path)` snapshots `sys.modules` and `sys.path` and registers `restore_imports` with `case.addCleanup`. It does this before it pops `plugin` and before the copy edits `sys.path`. So the scratch `plugin` and the scratch path entries are removed after each test, and the earlier `plugin` entry, or its absence, comes back. Both callers (:277, :288) pass `self`. No assertion changed.
- test_stale_body_port.py:15-17: loads `scripts/plugin.py` by path with `importlib.util` and no longer imports from `sys.path`, so a stale `sys.modules["plugin"]` can no longer stand in for it. `plugin.py` imports only `os`, `shlex`, and `sys`, so it needs no path entry. This matches the sibling pattern at test_retired_wrappers.py:25. The assertions at :18-20 are unchanged.
- Neither file gains or changes an assertion, table row, or claimed case. `mutation-items.sh` (listing mode) lists no item in either file.

## Blocking findings

None.

## Acceptance criteria

The delta changes no production code and no assertion, and the rebase left the port commit's content intact (range-diff above). Each verdict therefore stands from review-6, re-confirmed where the rebase could matter:

1. Model loads, is total, and sh/py pass: pass (review-6). The delta does not touch the model or its test.
2. `origin.commit` is the base tip and holds `locate.sh`; each outcome has a transition; each exit is used: pass, with a note. The model pins 5351180, the base when it was written. After the rebase that commit is an ancestor of the current base 9ce9418. `scripts/locate.sh`, `scripts/code-repo.py`, and `scripts/plugin.py` are byte-identical between the two (`git diff 5351180 origin/main --stat` on those paths is empty), so the pin still describes the base's `.sh` behavior. See notes.
3. Env beats config, and an empty env is ignored: pass (review-6).
4. Same path from inside the state dir: pass (review-6).
5. A lone `code-repo.py` is run, and a failure is not success: pass (review-6).
6. `locate.sh` gone, `script_cmd("locate")` gives `.py`, and `run.sh` still evaluates `shellSetup`: pass (review-6).
7. Docstring and no `locate.sh` in prompts or docs: pass (review-6). The rebase added no new reference; that criterion's grep scope is untouched by the delta.
8. Prompt calls match allow rules, and load budget passes: pass. `test_allow_coverage` (20 OK) and `test_load_budget` (8 OK) ran under `commands.lint` at this tip.
9. Existing tests now run `locate.py` with assertions unchanged: pass (review-6). The rebased `test_allow_coverage.py:228` assertion is the same one accepted there.
10. No INVARIANTS.md regressions: pass. The delta is test-only. The invariants review-6 checked hold, since the production diff is unchanged.

Rework 2 criterion (the `[x]` item at ticket line 84: restore the leaked `plugin`, and load the shipped `plugin.py` whatever `sys.modules` holds): pass by reading, as described above. The shard 4 single-process run and the `test-parallel.py` run come from the implementer's report (705 OK; 140/140 modules). I ran neither (review runs no acceptance tests).

Pre-existing tests edited: test_drive_end.py's `LockReaderTest` (call signature only) and test_stale_body_port.py (import mechanism only). No assertion changed, so the ticket's rule for existing tests is not engaged.

## Mutation record

`mutation-items.sh check` (run with and without `--skip-hash`) over origin/main, with implementer reports 5, 7, and 10, exits 1. Its only output is `no \`at <sha> <hash>\` line in the Mutation checks of ENG-286-implementer-10.md`. It reports no missing item row. The rework added or changed no assertion, row, or claimed case (the listing has no item in either delta file), so per the launch instruction this is not a finding. The earlier records still cover every listed item: the tests and code they ran against have not changed apart from the rebase's context lines. Acceptance-test report 9 wrote no tests, so no item is skipped.

## Linter

`commands.lint` passes at b50ed71: bash -n, py_compile, shellcheck -S warning (ran, clean), test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section does not apply.

## Non-blocking notes

- test_drive_end.py:155 `restore_imports` runs `sys.modules.clear()` and then restores the snapshot. That also drops any unrelated module first imported during the test, for example a stdlib module imported lazily. A later import then creates a second module object, so `isinstance` and `except` checks against classes from the first object could miss. I found no case that hits this. Popping only the keys added since the snapshot, and restoring `plugin`, would be narrower.
- tests/acceptance/models/locate.json:3 `origin.commit` is the pre-rebase base 5351180, not the current base tip. The `.sh` content is identical, so nothing breaks. Re-pin it if the criterion is read strictly.
- The rework fixes test isolation in modules outside this ticket's port. That is justified, because the branch's shard composition exposed the leak and CI would go red without the fix.

## Coverage

- Reviewed: the range-diff of both port commits across the rebase, plus the full delta in tests/acceptance/test_drive_end.py and tests/acceptance/test_stale_body_port.py.
- Compared against: tests/acceptance/test_retired_wrappers.py:25 and test_plugin_callers.py:36.
- Ran: `commands.lint`, and `mutation-items.sh` (listing and check).
- REPO.md Review checklist: the "Every diff" steps do not apply (no REPO.md, state format, or prompt change in the delta). The Scripts, Engine prompts, and Bot sections are untouched by the delta.
- Not inspected: UI (none). Acceptance runs: not mine to run.

## Verdict
verdict: APPROVE
tip: b50ed71a339a5376d04edb2ff547ce8216a84814
