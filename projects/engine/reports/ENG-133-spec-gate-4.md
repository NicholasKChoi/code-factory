# ENG-133 spec gate (4)

Verdict: READY

ticket-lint: no errors, no warnings. Base read at origin/main (ENG-131 integrated).

## Checked
- All three gaps from spec-gate-2 are closed: Scope and Unverified assumptions use `pass-context.sh check gate`, which matches the real script's unit list. Criterion 7 now covers directory, symlink and FIFO markers, and criterion 8 covers a malformed marker. Criterion 5 and Scope say `capped` reads its own fingerprint variable and add the unfinished-agent case.
- Grounded scope: the base `drive-loop.sh` has the single `plugin list --json` parse, the `plugin_args+=(--strict-mcp-config)` line, `summarize`, `unfinished_agents`, `fingerprint`, the forced-pick skip branch, and the `STUB` plugin-list branch in the test (line 15). The header format and `${plugin_args[1]:-installed}` match.
- Contracts match design/M3.md C1, C2 and the Behavior rules rows. The marker content `<tokens> <cap>\n` and the context definition match `pass-context.sh` at base. Its marker write goes through a symlink, so the loop's pre-session symlink rule is needed and tested.
- Existing tests: `test_drive_loop.py` pins only `changed=`, `total=` and ` pass 1: ok ` by regex, not the whole line, header or argv. `fixture.py` `REMOVED_VARS` already has the cap vars.
- Docs: the only statements of the stop rule and session flags are manage.md Fresh-session loop and the guide.md drive-loop paragraph ("until one changes nothing"). Both are in Scope, and so is CHANGELOG.
- No overlap with in-flight tickets on `drive-loop.sh`. The ticket adds no rule exception clause. `On merge: none` is valid. Risk `high` is correct.
- Hotspots (marker removal before the session, non-regular markers, `changed` and `capped` ordering, env path from loop to check, failed pass with marker) each have a criterion naming a test that fails when the logic breaks.

## Notes
- Criterion 6 only checks that a failed pass with a marker gives the same retry outcome. It does not pin that `capped` stays unchanged by that pass, which is a small edge.
- The relative order of the `cap:`, `issue: ... loaded more`, and background-agent lines is unspecified. Tests should assert presence only, as Scope says.
