# ENG-187 spec-gate report 6

Re-spec 2 check. Ticket-lint (`--graph`, `--spec`, base `origin/main`) printed no errors or warnings. Code read at `origin/main`; ENG-186 read from its ticket (not merged, Depends-on).

## Checks

- The gap from spec-gate-4 is closed. Scope now says ENG-186 (respec 2) owns the edit to the driver-args test's `assertEqual(args, argv)` and this ticket inherits it. It also states the rule that must hold: the comparison removes every hook registration, so session flags without hooks equal the driver args. ENG-186's ticket carries the matching edit and the same ownership statement, so the two agree.
- Grounding: `scripts/drive-loop.sh` has `settings_args` (lines ~203-210) and the `run_claude` call (~227). `tests/acceptance/test_drive_loop.py` has the `PLUGIN_LIST_CASES` tests (~705-733, ~1468). `commands/manage.md` Files (~221-228) and `docs/guide.md` (~476) carry the foreground-rule prose. The new script and test are marked new.
- Criteria are observable: a script subprocess test, a drive-loop test on the `--settings` value, and the driver-args test. None pins a stale count or list.
- Docs: only `commands/manage.md` and `docs/guide.md` state the foreground rule, and both are in Scope. The CI-wait background prose (manage.md ~1202, ~1901) is Bash, not `Agent`, and stays true.
- Dependencies are stated (ENG-186). Size is about 70 LOC. Risk `standard` is right: the hook is not a critical path, and failing open keeps a broken hook from blocking a pass. Unverified assumptions list the hook behavior. On merge `none`. No exception clause. No open questions. Diagram present.

## Notes

- `test_drive_loop.py` ~line 733 reads `json.loads(settings)["enabledPlugins"] if settings else None`. Once `--settings` is always passed, the implementer must adjust it. It is covered by "tests that pin the `run_claude` `--settings` value", which ENG-186 also owns.

## Verdict
verdict: READY
