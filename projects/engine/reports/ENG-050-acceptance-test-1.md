# ENG-050 acceptance-test 1

Verdict: PASS. Tip 60427709245ddb1e98ceca9ec319137cd0a19779 (no new commit; no new tests needed).
Harness ran: `python3 -m unittest discover -s tests/acceptance` at git 2.43.0: 277 tests, OK.

## Tests (written by the implementer, reviewed and mutation-checked here)
- test_checkout.py `StaleAdminDirTest.test_stale_dirs_are_counted_and_live_locked_ones_are_not`: no .git/worktrees, live, locked, relative-live: no line; gone, missing gitdir, empty gitdir, relative-gone: counted. PASS.
- `test_line_prints_on_every_path_and_leaves_the_admin_dirs_alone`: line with no root, empty root, and a judging pass; admin dirs unchanged; exit 0. PASS.
- test_discovery.py `test_due_fetches_without_starting_auto_gc`: pre-auto-gc hook not run by `due`, origin/main moves, plain fetch does run it. PASS.
- test_fetch_wording.py `test_every_git_fetch_command_skips_auto_maintenance`, `test_scan_finds_fenced_and_prefixed_commands`. PASS.
- Existing tests (including the two pinning clean leaves .git/worktrees alone, ScratchDocsTest) PASS.

## Mutation checks (all undone with git checkout; git diff --exit-code clean)
- scripts/discovery.sh:18 drop `--no-auto-maintenance`: fails "due started auto gc".
- scripts/checkout.sh:773 (admin loop) drop the `locked` test: fails, locked dir counted ('cleanup: 1 ...' != '').
- scripts/checkout.sh cmd_clean: move `report_stale_admin_dirs` after the no-root early return: every-path test and the count subtests fail.
- agents/ticket.md fetch line without the option: wording test fails on `git fetch origin`.
- Not mutated: relative-path resolution at checkout.sh:783 and CHANGELOG/header docs.

## Failures
None.

## Not expressible
- Relative `gitdir` from git 2.48+ `worktree.useRelativePaths` is simulated by hand-writing the file; prune behavior on locked dirs is not exercised (clean never prunes).
- The manage.md `clean` paragraph wording has no test (prose).
- Lint: `bash -n` and `py_compile` ran clean; shellcheck was not run separately.
