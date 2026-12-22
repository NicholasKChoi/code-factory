# ENG-291 implementer report

- Ticket: ENG-291 Port pass-context to Python
- Branch: `eng-291-port-pass-context`, base `origin/main` (c4a1099)
- Tip: `b623b680fdb73981e3641f8f310e2ea4364d218c` (two commits: model at 811fe1d, then the port)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-291-port-pass-context`
- `checkout.sh task` reused the checkout at base; no `origin/<branch>` ref existed, so no own-commit check applied.

## Files touched

- `tests/acceptance/models/pass-context.json`: total model, 13 states, 18 inputs, 30 transitions; `origin.commit` is the base tip c4a1099.
- `tests/acceptance/test_pass_context_model.py`: `ModelCase` test; builders and predicates generated from one `WORLDS` table; `ModelOriginTest` asserts the live `.sh` is gone.
- `scripts/pass-context.py`: the port (old header as docstring with the name changed, raw string so `\n` stays literal).
- `scripts/pass-context.sh`: deleted.
- `scripts/agent-cap-guard.sh`: call line is `python3 "$here/pass-context.py" check gate`; two header mentions changed to `.py`.
- `scripts/drive-loop.sh`: two comment mentions changed to `.py`.
- `commands/manage.md`: six call lines now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.py" check <unit>`; the Context cap text mention is `.py`.
- `commands/upgrade.md`: the allow-rule check list line names `pass-context.py`.
- `tests/acceptance/test_pass_context.py`: `SCRIPT`, the prompt-call name filter, and `AllowRuleTest`'s rule changed to the `.py` and `python3` forms; two rows added to the invalid-cap list.
- `tests/acceptance/test_drive_loop.py`: the stub's call runs the `.py` under `sys.executable`; the `over` docstring changed.

Search of `commands/ agents/ pipelines/ references/ scripts/ tests/` for `pass-context.sh` finds only `models/pass-context.json` (`origin.path`) and the `ModelOriginTest` assertion.

## Tests run

- `test_pass_context_model.py` on the live `.sh` before any `.py`: 30 tests OK. After the port, 61 tests (30 `sh` from the archive at c4a1099, 30 `py`, 1 origin test), OK.
- `test_pass_context.py`: 16 OK. `test_agent_cap_guard.py`: 11 OK. `test_allow_coverage.py`: 20 OK. `test_load_budget.py`: 8 OK.
- `scripts/test-parallel.sh`: 101/103 modules pass.
  - `test_drive_loop`: the 5 failures are all `claude_args_env` assertions. This session exports `CODE_FACTORY_DRIVE_CLAUDE_ARGS`, which the stub records. With it unset (`env -u`), all 82 tests pass, the cap test included.
  - `test_take_request`: `test_a_leftover_of_a_running_process_is_left_alone` fails with `PermissionError not raised`. I did not run it at the base; the test touches no file this ticket changes.
- Invariants encoded: exit codes and stdout for off, ok, over, marker not writable, stream unreadable, and each usage error, equal for the `.py` and the archived `.sh`. A cap is valid only as an all-ASCII-digit string. Booleans count as 0. Only the last top-level assistant event counts. The off shortcut never reads the stream.

## Pre-existing tests edited

- `test_pass_context.py:SCRIPT`, the `PromptCallTest` name filter, and `AllowRuleTest` rule: name and interpreter forms only, as step 3 of the ticket allows. Assertions are unchanged.
- `test_pass_context.py:test_invalid_cap_exits_2_whatever_the_stream_variable_holds`: two rows added (trailing-newline cap, non-ASCII-digit cap). The existing rows keep their assertions.
- `test_drive_loop.py` stub `subprocess.run` call, and the `over` docstring: interpreter and name only.

## Doc claims

- `scripts/pass-context.py` docstring: the old header verbatim with `pass-context.sh` changed to `pass-context.py`. Behavior is shown by the model passing on both impls.
- `scripts/agent-cap-guard.sh` header: "Then context: `pass-context.py check gate`" and "a usage-cap.py or pass-context.py error". The call at line 69 is `python3 "$here/pass-context.py" check gate`.
- `scripts/drive-loop.sh` comments: the cap-marker paragraph and the `marker=` comment name `pass-context.py`. They are the same statements with the new name.
- `commands/upgrade.md`: "`pass-context.py`: every context-cap check in a drive pass is denied, ...". The denial statement is unchanged.
- `commands/manage.md`: "(`pass-context.py`'s header is the contract; ...". The `.py` docstring holds that contract.
- The model and test docstrings describe `WORLDS`, the builders, and the predicates; `test_pass_context_model.py` generates them from `WORLDS`.

## Pinned outputs

None pinned from an engine; every value comes from the `.sh` header and was verified on the live `.sh` first.

## Mutation checks

`mutation-items.sh` line: `at b623b680fdb73981e3641f8f310e2ea4364d218c 3cf508c3249b744f`

The script lists only the origin test as a `test` item and its assertion. The generated model tests and the rows added to `test_pass_context.py` are not listed, so they are checked below as extra rows.

| item | break | alternative | failing assertion |
|------|-------|-------------|-------------------|
| tests/acceptance/test_pass_context_model.py:127 | create `scripts/pass-context.sh` in the scratch | | tests/acceptance/test_pass_context_model.py:128 |
| claim tests/acceptance/test_pass_context_model.py:127 the live pass-context.sh is gone | same | | tests/acceptance/test_pass_context_model.py:128 |
| tests/acceptance/test_pass_context_model.py:128 | same | | tests/acceptance/test_pass_context_model.py:128 |
| extra: `<` vs `<=` (`scripts/pass-context.py:91`) | `<=` | the rejected inclusive-at-cap alternative | `test_pass_context.py:137`; model `check-at-cap`, `check-at-cap-marked` (`modelcheck.py:371`) |
| extra: last event vs maximum (`pass-context.py:68`) | `max(tokens, sum(...))` | max over events | `test_pass_context.py:142`, `:178`; model `check-last-wins`, `check-no-usage`, `check-bool-usage` |
| extra: whole-string ASCII digits (`pass-context.py:84`) | `re.search("^[0-9]+$", cap)` | `$`-anchored match | the trailing-newline row at `test_pass_context.py:98`; model `usage-cap-newline` (`modelcheck.py:371`) |
| extra: ASCII digits only (`pass-context.py:84`) | `cap.isdigit()` | Unicode digits | the non-ASCII row at `test_pass_context.py:98`; model `usage-cap-non-ascii` |
| extra: booleans count as 0 (`pass-context.py:52`) | drop the bool exclusion | | model `check-bool-usage` (`modelcheck.py:375`, stdout); `test_pass_context.py` does not cover it, the model does |
| extra: sub-agent events skipped (`pass-context.py:66`) | drop the check | | `test_pass_context.py:162`, `:142`; model `check-last-wins`, `check-skipped-lines`, `check-no-event` |
| extra: ok leaves the marker (`pass-context.py:91`) | write the marker on ok | | `test_pass_context.py:193`; model `check-under` |
| extra: over writes the marker (`pass-context.py:96`) | skip the write | | `test_pass_context.py:186`; model `check-above`, `check-at-cap` |
| extra: stream not read before off (`pass-context.py:86`) | read the stream first | | `test_pass_context.py:118`; model `off-cap-*` on `missing` and `unreadable` |
| extra: cap `00` is off (`pass-context.py:86`) | off only for the literal `0` | | `test_pass_context.py:118` (cap 00 row); model `off-cap-00` |
| extra: unset or empty stream is off (`pass-context.py:86`) | drop the stream test | | `test_pass_context.py:118`; model `off-stream-unset`, `off-stream-empty` |
| extra: argument errors before env (`pass-context.py:80`) | drop the argument check | | `test_pass_context.py:72`; model `usage-*` |
| extra: bad cap is usage when the stream env is empty (`pass-context.py:84`) | move the cap check after the off shortcut | | `test_pass_context.py:98`; model `usage-cap-*` |
| extra: over with an unwritable marker exits 3 (`pass-context.py:100`) | return 0 | | `test_pass_context.py:87`; model `check-marker-dir` |
| extra: unreadable stream exits 1 (`pass-context.py:75`) | exit 2 | | `test_pass_context.py:129`; model `check-missing`, `check-unreadable` |
| extra: stderr names the script (`pass-context.py:74`, `:99`) | drop `.py` from one message; reword the marker message | | model `check-missing`, `check-marker-dir` (`modelcheck.py:375`) |
| extra: every unit reaches the check (`pass-context.py:42`) | drop `babysit` | | `test_pass_context.py:87`, `:222` |
| extra: guard's call names the `.py` (`agent-cap-guard.sh:69`) | revert to `bash "$here/pass-context.sh"` | | `test_agent_cap_guard.py` (17 errors) |

Checks ran in the `mutate-ENG-291` scratch (`checkout.sh scratch`), which needs no dependency install. Each break was reset with `git checkout -- <file>` and `git diff --exit-code`. Provisioning commands: none.

`tree-record.sh` on the task checkout, before and after: status listing empty, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match. Inside the sandbox it exits 1 (`fatal: could not open '.bash_profile' for reading: Permission denied`, from the sandbox's placeholder dotfiles). Both records were taken with the sandbox disabled for that read-only script.

## Codegen, build, lint

- codegen and build: not set.
- lint pieces run: `bash -n` and `shellcheck -S warning` clean on `agent-cap-guard.sh` and `drive-loop.sh`; `python3 -m py_compile` clean on the new script and the three test files; `migration-check.sh` printed nothing; `test_allow_coverage.py` and `test_load_budget.py` pass.
- `commands.unit` (`bot/tests`): not run; no bot file changed.

## Invariant check

- Rules agree across agents: the six `manage.md` call lines, the `upgrade.md` list, and the guard now agree on `pass-context.py`.
- Plugin paths stay portable: the changed calls keep `${CLAUDE_PLUGIN_ROOT}`.
- Merging stays gated: the script reads a stream file and writes a marker, and opens or merges no PR.

## Unverified assumptions added

None.

## Defects and out-of-scope findings

- Defects in code this ticket adds: none.
- Out of scope, kept as in the `.sh` per the ticket: a cap of more than 4300 digits makes `int()` raise a traceback (exit 1) in the non-off path. Bash's `^0+$` handles any length, and the `.py` keeps that for the off check via `cap.strip("0")`. Not model-covered.
- `/tmp/placeholder` was created by a stray Write of mine; the sandbox could not delete it (read-only fs). It is outside the repo.
- `test_take_request` failure above (not run at base).

## Verdict
verdict: needs_review
tip: b623b680fdb73981e3641f8f310e2ea4364d218c
