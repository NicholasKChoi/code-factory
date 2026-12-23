# ENG-321 ticket report 1: no ticket written, the named defect is already fixed on origin/main

## Finding

The backlog item says `tests/acceptance/test_stale_body_port.py:16` imports `plugin` bare. At `origin/main` it does not.

- Commit 76b6f1f7 ("Port scripts/locate.sh to locate.py ...") changed `test_script_cmd_resolves_stale_body_to_the_python_script`. It now loads `scripts/plugin.py` with `importlib.util.spec_from_file_location("plugin", os.path.join(SCRIPTS, "plugin.py"))` and `module_from_spec`, never touching `sys.modules`. The bare `import plugin` came from 4556fcd2. I read this with `git log -p` on `origin/main`.
- A scratch-dir `plugin` cached in `sys.modules` therefore cannot reach that test any more. `SCRIPTS` is `PLUGIN_ROOT/scripts`, so `script_cmd` resolves `stale-body.py` from the real scripts dir.
- PR #387 (`eng-304-port-pull-main`, OPEN) failed on a base that predates 76b6f1f7. A rebase picks up the fix. The RCA (`reports/pr-385-387-rca-1.md`) assumed the bare import.

## Remaining exposure

The tests below still import `plugin` bare. All of them insert the real scripts dir, so they only fail if some earlier test caches a scratch-dir `plugin`.

- Bare importers still on main: `test_merge_message.py:463`, `test_question_bot_wrapper.py:323` (both inside tests), and `test_locate.py`, `test_run_command.py`, `test_serve.py` (module level).
- `test_drive_end.load_module_at` already guards this: it pops `plugin` and restores `sys.modules` in a cleanup.
- I found no test at the base that leaves a scratch `plugin` in `sys.modules`. The RCA's "likely sources" (`test_merge_message.py:463`, `test_question_bot_wrapper.py:323`) both insert the real `PLUGIN_ROOT/scripts`, not a scratch copy. The real source of the cached scratch copy is unproven.
- A Bug ticket needs a regression test that fails at the base. I cannot name one, because the named test passes at `origin/main` whatever the shard order.

## Recommendation

- Close the backlog item as already fixed by 76b6f1f7.
- If the owner still wants hardening, the source of the scratch-cached `plugin` must be found first. That would be a new item with a reproduction (a shard order that fails at `origin/main`), not this one.
- Priority, had a ticket been written: low. No ticket was written; no file under `tickets/` was created and no scratch checkout was made.

## Verdict
verdict: NEEDS_DESIGN
