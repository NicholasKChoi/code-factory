# ENG-187 spec-gate report 4

Re-spec check after ticket-3 (Q181 option B). Ticket-lint (`--graph`, `--spec`, base `origin/main`) printed no errors or warnings. Code read at `origin/main`; ENG-186 read from its ticket (not merged).

## Checks

1-2 and 4-17 as in spec-gate-2, still holding: scope files exist, risk standard is right, no open questions, docs (`commands/manage.md` Files, `docs/guide.md`) are in Scope, On merge `none`, no exception clause. The driver is now consistently out of scope in ENG-186 and ENG-187.

Gap found in item 2 (existing tests): the criterion and Scope say the driver-args test is unchanged, but that test cannot stay unchanged.

- `tests/acceptance/test_drive_loop.py` around lines 1450-1475 (the test over `PLUGIN_LIST_CASES`) builds the expected `CODE_FACTORY_DRIVE_CLAUDE_ARGS` list and then asserts `self.assertEqual(args, argv)`, where `argv` is the `run_claude` session's argv minus `-p`, `--model`, `--output-format` and `--verbose`. Once `run_claude` always passes a `--settings` value with the hooks (ENG-186, then ENG-187) while `driver_args` stays without them, that equality fails even for a case with no other plugin (the session gets `--settings`, the driver args do not). With another plugin enabled the two `--settings` values also differ.
- ENG-186's ticket says "any other test keeps its assertion" and does not name this test either, so neither ticket owns the edit. An implementer would guess.

## Notes

- `pipelines/milestone.md` launches the discovery scanner in the background in the interactive flow; a drive pass does not reach it.

## Spec gaps

- Acceptance criteria 5 and Scope Tests - the driver-args test (`test_drive_loop.py`, the `PLUGIN_LIST_CASES` test with `self.assertEqual(args, argv)`) is declared unchanged, but its `args == session argv` check breaks once the session's `--settings` carries the hooks and the driver's does not - the implementer must either edit it or fail the criterion - state that this test's session-argv comparison is adjusted to compare the session argv with the hooks removed from `--settings` (the driver's value stays the `enabledPlugins` map only), and name which ticket makes the edit (ENG-186 if it lands first, so ENG-187 inherits it; otherwise this ticket), then reword criterion 5 so "unchanged" covers only the driver's expected args value, not the session-argv equality.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
