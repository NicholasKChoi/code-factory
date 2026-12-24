# ENG-319 review 4

Branch `eng-319-serve-port-validation`, tip `f2228576ba6f545107475aa3a1193cbb4cc10a63`, base `origin/main` (753efc82). Full review (first review of this ticket). Scratch `review-eng-319-serve-port-validation`.

## Blocking findings

None.

## Acceptance criteria

1. pass. `scripts/serve.py:43-48` `bad_port` accepts only `re.fullmatch(r"[1-9][0-9]{0,4}")` with `int <= 65535`. `fullmatch` rejects a trailing `\n`, and the `[0-9]` class rejects non-ASCII digits. It is called at `serve.py:139` (start, after the count check at :135, before the joins at :142-143) and at `serve.py:189` (stop/status, after the count check at :186, before `stop()` and the status join at :193), and each call returns 2. The stderr message holds `%r` of the value. `test_serve.py:204-211` covers all 13 bad values on all three subcommands (exit 2, `repr` in stderr, empty stdout). `test_serve.py:213-229` plants `code-factory/x.pid` (where `serve/../x.pid` resolves) holding a live `start_new_session` sleep's pid. It asserts that stop and status exit 2, that the victim is still alive (`poll() is None`), and that the file still exists. After `start ../x` it asserts that nothing appears in the parent beside `serve` and that `serve/` is empty. The implementer's base run failed at `:221` (`0 != 2`), which is the bug's own assertion.
2. pass. `test_serve.py:237-243`: status with 1 and 65535 exits 0 and prints `stopped`; 0 and 65536 exit 2. The record breaks are `{1,4}`, `< 65535`, and exempting 0 or 65536.
3. pass. `test_serve.py:245-251`. The row `["../x","../x"]` puts a bad value at the port position with too few args, so a port-first check would change the message. The record break `len(args) > 2 and bad_port(args[2])` fails at `:250`.
4. pass (by the record; I ran no acceptance tests). The diff leaves the pre-existing tests in `test_serve.py:1-191` and `test_serve_model.py` untouched. The implementer reports 66 tests OK.
5. pass. `references/common.md:130`: "`<port>` must be a TCP port number (1 to 65535); anything else exits 2." This matches `bad_port` and its two call sites.
6. pass. I ran `commands.lint` in the scratch: bash -n, py_compile, shellcheck step, `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), and migration-check all pass.
7. pass. See Invariants.

Bug type: the regression record is present and fails at base on the assertion that names the bug (`test_serve.py:221`). The fix sits at the cause, where the port is joined into paths.

## Invariants touched

- Rules agree across agents: holds. The other statements of the call (`agents/review.md:53,64`, `commands/manage.md:65`, `commands/init.md:181`) name `<port>` without a rule and do not contradict the new one. No script calls `serve.py` with a non-numeric port.
- Merging stays gated: holds. The diff adds no `gh pr` call.
- Plugin paths stay portable: holds. The `common.md` call line keeps `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades: not touched. The diff changes no state format or layout; pid and log names are unchanged for valid ports.

## Spec checklist

The Contracts, Scope, and Naming items hold: no Out-of-scope work, no invented constant (1-65535 is the TCP range), and the name `bad_port` states its intent. Engine invariants: the agreement item holds and the gh pr item holds; the others do not apply.

## Mutation record

`mutation-items.py check <task checkout> origin/main ENG-319-implementer-3.md` printed nothing (exit 0), so every item has a row with a real failing line and the hash is current. Reading the rows: each failing line is the item's own assertion, and the claim rows cover each name claim of the four tests ("exits 2", "naming it", "for every subcommand", "touches nothing outside the state dir", "range ends accepted", "just past them not", "count checked before the port"). The rejected alternatives are a numeric match that allows a leading zero, and a prefix match (`re.match`). None of the tests or code changed after the record (the record is at tip).

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `tests/acceptance/test_serve.py:231-235` `kill_victim` repeats `ServeProcessTest.kill_group` (`test_serve.py:133-137`). Moving that helper into `ServeCase` would let both classes share it.
- `references/common.md:130`: the edited line is about 170 characters long, while the surrounding prose wraps near 105. It renders the same.
- `bad_port` prints as a side effect of a predicate. This is acceptable for a single-file CLI and matches the script's print-and-return style.

## Coverage

I reviewed `scripts/serve.py` (whole file), the whole of `tests/acceptance/test_serve.py`, and `references/common.md` Processes, and grepped every prompt and script statement of `serve.py`. There is no `REVIEW.md`. The REPO.md Review checklist "Every diff" steps and the "Scripts" section applied:
- The usage header matches the parsing and exit codes.
- No git commands are involved.
- No destructive step depends on new output: the check only adds an earlier exit.

The "Engine prompts" section applied to `common.md`: the changed sentence only describes the script. UI inspection did not run because `commands.preview` is empty and the diff has no UI. I ran no acceptance tests, per my role.

## Verdict
verdict: APPROVE
tip: f2228576ba6f545107475aa3a1193cbb4cc10a63
