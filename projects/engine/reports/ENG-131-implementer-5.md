# ENG-131 implementer report 5

- Ticket: ENG-131 (pass-context.sh and the manager's context-cap checkpoints)
- Branch: `eng-131-pass-context-check`, base `origin/main` (b393358)
- Tip: `701014947d27406d61deb3c60c1f5c2044580996` (3 commits: feature, test-assertion removal, changelog narrowing)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-131-pass-context-check`
- Checkout was created fresh (no pre-existing checkout), so no own-commit record or check applied.

## Files touched

- `scripts/pass-context.sh` (new): `check <unit>`; unit table `gate`, `batch-gate`, `milestone-stage`, `ticket-stage`, `discovery`, `debug`, `babysit`; usage header with units, rejected points, inputs, stdout forms, exits, marker.
- `scripts/allow.sh`: base rules `Bash(bash $scripts/pass-context.sh *)`, `Bash(python3 $scripts/drive-cost.py *)`; header "Always allowed" names both.
- `commands/manage.md`: Files gains the **Context cap checkpoints** paragraph (one literal call per unit, where each runs, rejected points, action per exit); Run log names the `cap:` line; Mode `drive` Terminal conditions gains **Context cap**.
- `commands/upgrade.md`: Permissions check looks up both scripts, lists both as needing no flag, adds the `pass-context.sh` cost clause.
- `commands/init.md`: base-group bullet names both scripts.
- `docs/guide.md`: `LOOP` row adds `pass-context.sh`.
- `tests/acceptance/fixture.py`: `REMOVED_VARS` gains `CODE_FACTORY_DRIVE_STREAM`, `CODE_FACTORY_DRIVE_CONTEXT_CAP`.
- `tests/acceptance/test_pass_context.py` (new): case table, unit/rejected tables, stream, marker, prompt-call, and allow-rule tests.
- `CHANGELOG.md`: one Unreleased entry.

## Tests

Acceptance spec file added: `tests/acceptance/test_pass_context.py`. Single-file command (no `acceptanceSetup`), from `tests/acceptance`:
`timeout 300 python3 -m unittest test_pass_context test_allow_coverage test_checkout.InstallDocsTest test_simplify_proof.SimplifyProofAllowTest` -> Ran 39, OK (final tip). The whole acceptance suite was not run (acceptance-test's).

Invariants encoded: an unknown unit or bad argument exits 2 before env/stream are read and never touches the marker; invalid cap exits 2 whatever the stream var holds; off never reads the stream; inclusive comparison at the cap; only the last top-level assistant event counts; context is the sum of the three input fields (absent = 0, output excluded); non-object lines skipped; marker replaced on over, untouched on ok/off, unwritable marker keeps exit 3; every prompt call is accepted by the script; base group carries both rules.

`commands.unit` (`python3 -m unittest discover -s bot/tests`): Ran 114, OK (37 skipped, discord.py absent).

Pre-existing tests edited: none.

## Mutation checks

Ran in the `mutate-ENG-131` scratch (`checkout.sh scratch ... mutate-ENG-131 eng-131-pass-context-check eng-131-pass-context-check`), driven by a scratch script outside the repo that applies one break, runs the named tests, then `git checkout -- <file>` and `git diff --exit-code` before the next. No provisioning needed (stdlib only, no codegen, no acceptanceSetup).

Task-checkout record before scratch: status empty, `git diff --binary HEAD | git hash-object --stdin` = `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391`. After removing the scratch: status ` M tests/acceptance/test_pass_context.py`, hash `53fb07ca...`. The difference is only my own deliberate edit made during the checks (deleting the dead assertion below, then copied into the scratch and committed there); nothing from the scratch leaked. That edit was then committed on the task branch.

Breaks (all in `scripts/pass-context.sh` unless named) and what failed:

- `*) usage ;;` -> `*) ;;` (rejected alternative: no unit table): `test_a_name_not_in_the_table...` every row (simplify, suite, tech-lead, push, auto-merge, rebase, rebases, routing, question, GATE, gate-x, empty, "gate batch-gate", check): `(3, 'over 130000 120000') != (2, '')`.
- Write the marker before the arg check (rejected alternative: env/stream read before rejecting): every row of the rejected-name and argument-error tests on the marker assertion (`'x\n' != 'old marker\n'`).
- `$# -ne 2` -> `$# -lt 2`: argument-error row `extra argument`.
- drop `$1 != check`: row `another subcommand`.
- usage to stdout: every usage/invalid-cap row on the `(code, stdout)` tuple; usage silenced: same rows on `assertIn("usage", stderr)`.
- Drop each unit from the `case` (7 breaks): exactly that unit's row of `test_every_table_unit_reaches_the_cap_check`.
- Remove cap validation: all 10 invalid-cap rows; validation gated on stream set: the 5 `stream=None` rows.
- Drop `-z $stream`: rows `stream unset`, `stream empty`; drop `-z $cap`: `cap unset`, `cap empty`; drop `^0+$` test: `cap 0`, `cap 00`, `cap 0, over-cap stream` rows and the marker assertion; `^0+$` -> `^0$`: row `cap 00`; `echo off` -> `echo of`: every off row and every prompt-call row; extra stderr in off: every off row (stderr element).
- Missing stream exit 1 -> 0: both unreadable rows; message without path: both rows on `assertIn(path, stderr)`.
- `tokens < cap` -> `tokens <= cap` (rejected alternative: strict at the cap): row `120000`.
- `ok` line format: row `119999` and `test_ok_leaves_the_marker` stdout; `over` line format: row `120000`, every unit row, unwritable-marker test.
- `tokens = max(tokens, sum(...))` (rejected alternative: peak): last-event test (`over 200000`).
- Drop the `parent_tool_use_id` filter (rejected alternative: count sub-agent): last-event test (`over 300000`) and no-top-level test (`over 500000`).
- Drop the `type == assistant` filter: no-top-level test (`ok 9`).
- Drop `input_tokens` / `cache_creation_input_tokens` / `cache_read_input_tokens` from the sum: each fails the two rows where that field is present; add `output_tokens`: all three rows.
- `except ValueError: continue` -> `break`: rows `cut-off object` and `empty` (both token values, stdout token assertion `'150000' != ...` and exit assertion); drop the `isinstance(event, dict)` check: rows `array`, `scalar`, `null` (exit assertion, traceback).
- Marker not written / opened in append mode: `test_over_replaces_the_marker`; final `sys.exit(3)` -> `sys.exit(0)`: that test's exit assertion (`0 != 3`); write marker on ok: `test_ok_leaves_the_marker`; marker failure exits 1: unwritable test tuple; marker failure silent: unwritable test stderr assertion.
- `commands/manage.md` one call -> `check <unit>`: prompt-call row `check <unit>`; -> `check rebase`: row `check rebase`; rename every call path: `assertGreater(len(calls), 0)`; prefix one call with `timeout 30`: `test_allow_coverage...test_every_prompt_call_is_allowed_or_exempt`.
- `scripts/allow.sh` drop the pass-context rule: allow test row and `test_every_prompt_call_is_allowed_or_exempt`; drop the drive-cost rule: its allow row; no print of added rules: both rows on the stdout assertion; no write: both rows on the settings assertion.
- `tests/acceptance/fixture.py` drop `CODE_FACTORY_DRIVE_STREAM` (run with both vars exported): row `stream unset`; drop `CODE_FACTORY_DRIVE_CONTEXT_CAP`: row `cap unset, stream missing`.

Deleted as unfailable: `OffTest` `assertFalse(os.path.exists(missing + ".cap"))` (a cap-0 run that reached Python would exit 1 on the missing stream before any marker write).

Scratch removed with `checkout.sh remove` (succeeded).

## Codegen, build, lint

- codegen, build: not set in REPO.md.
- lint (`commands.lint`, bash -n, py_compile, shellcheck -S warning present at /usr/bin/shellcheck): clean.
- Script also run against a copy of a real stream (`drive-81c9f98dadbd36f9.out`): cap 50000 -> `over 128360 50000`, exit 3, marker `128360 50000`; cap 900000 -> `ok 128360 900000`. The copy and its marker were deleted.

## Doc claims

- `scripts/pass-context.sh` header: unit list and rejected points -> the `case` in the script; "An argument error exits 2 before the env or the stream is read" -> arg check and `case` run before `stream=`/`cap=` assignments; stdout forms and exits -> `usage`, the off branch, and the Python `ok`/`over`/`sys.exit(1)`/`sys.exit(3)`; marker -> `open(stream + ".cap", "w")` only in the over path.
- `scripts/allow.sh` header "pass-context, drive-cost" in Always allowed -> the two `rules` entries.
- `commands/manage.md` Files paragraph: calls and units -> script `case`; "the script has no unit for those points" -> `case` names only the seven units; exit actions per ticket Scope 3. Terminal conditions **Context cap** and Run log `cap:` per ticket.
- `commands/upgrade.md`: "without the `pass-context.sh` rule every context-cap check in a drive pass is denied, so the pass logs an `issue:` and runs past the cap" -> manage.md exit rule (denied call: continue, one `issue:`).
- `commands/init.md`, `docs/guide.md`: list entries only.
- `CHANGELOG.md`: "It accepts only a fixed set of checkpoint units and has none for a point inside a Batch gate or a Rebases step" -> `case`; "Until `drive-loop.sh` exports the stream path and cap, every check prints `off`" -> off branch on unset vars, and `scripts/drive-loop.sh` on this base exports neither (`grep` finds no `CODE_FACTORY_DRIVE_STREAM` there).

## Pinned outputs

None beyond the design samples (`ok 119999 120000`, `over 120000 120000`).

## Invariant check

- Rules agree across agents: the checkpoint rule is stated once (manage.md Files); the only list of how a drive pass ends (manage.md Terminal conditions) gained Context cap; the base-group lists in upgrade.md and init.md name both scripts. grep of `commands/ agents/ pipelines/ references/ docs/` found no other terminal-condition list.
- Merging stays gated: neither script adds a PR open, ready, or merge step.
- Plugin paths stay portable: every manage.md call is `${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh`.
- No REPO.md field, state file, or state-dir change; no migration.

## Unverified assumptions

None added. Confirmed against a real stream (`drive-81c9f98dadbd36f9.out`): top-level assistant events carry `parent_tool_use_id: null` and `message.usage` with the three input fields; the script read 128360 from it.

## Out-of-scope findings

None.

## Status

`needs_review`
