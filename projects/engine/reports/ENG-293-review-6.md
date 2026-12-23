# ENG-293 review 6

- Branch `eng-293-port-discovery`, tip 3ab5ce6bc8b00983c94aec114bb3b47c12fc8b52, base `origin/main` 5351180519d178bd78d64707de780835537982d9 (first review, full diff).
- Implementer report: `reports/ENG-293-implementer-5.md`. No acceptance-test report exists for this ticket.

## Blocking findings

- `agents/discovery.md:75` - contract (text) - the `uncovered` call line is `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py uncovered "$FACTORY_DIR" <issue watermark>`, with the plugin path unquoted. Criterion 12 and Scope item 3 (Prompts) require every prompt call line for the script to use the form `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py"`, and `pipelines/discovery.md:20` already uses it. The allow rules accept both forms (`test_allow_coverage` passes), so nothing breaks at runtime, but the criterion fails as written. Direction: replace the backticked call on line 75 with exactly `` `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py" uncovered "$FACTORY_DIR" <issue watermark>` prints: ``. Facts kept: the `uncovered` subcommand, the `"$FACTORY_DIR"` argument, the `<issue watermark>` argument, and the trailing `prints:`.

## Acceptance criteria

1. Model passes for `sh` on the live `.sh` before the `.py`, and for both after; no `ModelError`; covers Scope item 1; `origin.commit` is the base tip - **pass**. Commit `c15a17d` adds only the model and its test. `origin.commit` is `5351180` = `origin/main`, and `origin.path` is `scripts/discovery.sh`. 139 transitions over 10 states and 43 inputs cover each listed case: interval forms, unparsable intervals, the docs sha gate, base moved, the issue mark, gh failing, garbage JSON, every record error, every base fallback, uncovered word-boundary and above cases, usage, and the four no-REPO.md exits. Implementer's record: 139/139 for both impls.
2. `due` order and exit codes; the docs sha gate; the standalone mark and gh-failure checks - **pass**. Model transitions `due-*`. The record holds the breaks `> mark` -> `> 0`, "failing gh counts as due", and "sha gate removed or always skipped", each failing at modelcheck.py:375.
3. `record --sha` with an abbreviated rev stamps the full SHA; without `--sha` stamps the base; a bad rev or a bad mark exits 1 and leaves the file byte-identical - **pass**. Transitions `record-milestone-abbreviated-sha-*`, `record-sha-not-a-commit-*`, `record-mark-without-equals-*`, and `record-valid-sha-then-bad-mark-*`, whose state predicates compare the `garbage` state text exactly. The pre-existing `test_discovery.py` test also asserts the file stays absent.
4. `uncovered` ascending output, glued `#<n>` ignored, gh failure names `discovery.py` - **pass**. `input_uncovered_lists` includes `abc#4` and `#410`. The `^{script} uncovered: gh failed: ` pattern resolves to `discovery.py` under `py`.
5. Missing REPO.md exits 2 for all four commands; the usage and unknown-command errors exit 1 with a stderr line naming `discovery.py` - **fail (spec gap)**. The exit-2 half and the usage half pass: the four `*-no-repo-md` transitions, and `usage: {script} ...`. The unknown-command line is `unknown command: frobnicate` (model transition `unknown-command`, `scripts/discovery.py:123`) and does not name the script. Scope items 1 and 2 pin that exact text and forbid fixing `.sh` behavior. See Spec gaps.
6. Missing-model check passes with the `.sh` gone; a test asserts `.sh` absent and `.py` present - **pass**. `test_discovery_model.py:292`. The implementer's full-suite run (129/129 modules) includes the missing-model check.
7. Shebang, docstring, runs without the exec bit, finds `code-repo` through the resolver, and exits non-zero without it - **pass**. `test_discovery.py:274`, `:280`, `:293`. `code_repo()` uses `plugin.script_cmd` (`discovery.py:162`).
8. `drive-loop.sh` reaches `due` through `discovery.py` and logs the `.py` exit-2 line - **pass**. `drive-loop.sh:670`, `:674`. `test_drive_loop.py:1436` runs a due session against the tree, which now holds only `.py`. `:1480` checks the `.py` line, which the base's `.sh` line fails.
9. The plugin-updated check treats `discovery.py` as required - **pass**. `plugin_files` at `drive-loop.sh:156`. `LITERAL` at `test_drive_loop.py:1996` feeds the existing removal and missing-file loops (`:2114`, `:2131`, `:2149`). `PluginUpdateRequestTest.end` removes `discovery.py`.
10. `next.py` reads `due` from a `.py`-only root and picks `discover`; a failing `due` is not due - **unverified by review**. `next.py` needs no call edit (`next.py:312` already uses `script_cmd`). The pre-existing `test_plugin_callers.py:225` row shows it resolves the `.py` stub. I found no test of the `discover` pick or of a failing `due` in a `.py`-only fake root. Acceptance-test owns that test (Feature ticket).
11. No reader of `due exited` fails on the `.py` form - **pass**. `git grep "due exited"` over `scripts bot hooks tests` finds only the producer and the test's expected line.
12. No `discovery.sh` in commands/references/agents/pipelines/docs/templates/README, and every call line uses the quoted form - **fail**. No `.sh` mention remains, but `agents/discovery.md:75` is unquoted (blocking finding above).
13. Other pre-existing tests keep their assertions; load-budget, allow-coverage, and lint pass; `bash -n` and shellcheck pass on drive-loop.sh - **pass**. Every pre-existing test edit is a file-name, call-line, or message-name change. I ran `commands.lint` and it is clean (shellcheck, allow_coverage 20 OK, load_budget 8 OK, migration-check). See note 1 on `test_allow_coverage.py`.
14. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- Rules agree across agents - holds. Every prompt statement of the script names `.py`. The `upgrade.md` denied-call list, `manage.md`, `pipelines/discovery.md`, and `agents/discovery.md` agree, except for the quoting finding, which is a form issue, not a rule disagreement.
- Merging stays gated - holds. No `gh pr` call was added.
- Plugin paths stay portable - holds. Call lines keep `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped - not touched. The `discovery.json` format and the REPO.md fields are unchanged.
- No owner answer is lost - not touched (no `bot/` change).

## Port fidelity (correctness trace)

Traced `discovery.py` against the base `discovery.sh`:
- Order matches: code-repo first, then the REPO.md read, then the due-only fetch, then the SHA lookup, then the body. A failing code-repo exits with its own code, as under `set -e` (`discovery.py:166-168`).
- The `baseBranch` regex matches the `sed` expression on the first matching line, and an empty value becomes `main`.
- An unreadable REPO.md exits 2.
- The fetch failure is ignored.
- The `origin/<base>`, then `<base>`, then empty fallback matches.
- The heredoc body is verbatim apart from the `NAME` substitution in messages. `sys.exit(main())` returns 0 after `record`, `base`, and `uncovered` success, as the heredoc did.

I found no inversion or off-by-one.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

1. `tests/acceptance/test_allow_coverage.py:154-155`: Scope item 3 says these synthetic lines "stay as they are". With `discovery.sh` deleted, `allow.py:111` stops emitting the `.sh` rule, so unchanged lines would turn the test red, which criterion 13 forbids. The edit changes only the call line and keeps every assertion, and it matches the `code-repo` port's precedent (`ddd57f4`). I accept it; the ticket sentence's premise was wrong.
2. `REPO.md` `exemplars` still lists `scripts/discovery.sh`, which this branch deletes. That file is state, not code, so the manager or retro should repoint or drop the entry after merge. The implementer also noted this.
3. `discovery.py:166` and `:204`: the `code-repo` and `git fetch` subprocesses have no timeout, unlike the sibling `link.py:137`. The `.sh` had none either, and the ticket pins "the same timeouts", so this is a candidate follow-up, not a defect of the port.
4. The implementer's out-of-scope finding stands. A non-object `discovery.json` (`[]`) or a directory at that path crashes `due` with exit 1, which `drive-loop.sh` reads as "not due". The behavior is inherited, and the implementer's report has it as a `[follow-up ENG-293]` item.

## Coverage

- Files reviewed: the whole diff (13 files).
- Model JSON: I read its header and the usage, unknown-command, no-REPO.md, gh-fails, and uncovered transitions, not all 139.
- Context read: siblings `scripts/link.py`, `scripts/plugin.py`, and `tests/acceptance/fixture.py` `run`; the allow-rule emission in `scripts/allow.py`; `tests/acceptance/test_plugin_callers.py:225`.
- Mutation-record check: `mutation-items.sh check` exit 0, no item findings. It printed `skipped tests/acceptance/models/discovery.json: unrecognized test file kind`, so the model JSON is not itemized by the script. Model breaks are recorded per transition in the implementer's report, and I judged them by reading.
- I read the claim rows for `test_discovery.py:274`, `:280`, `:286`, `:293` and `test_discovery_model.py:292`, and each failing line checks its claim.
- Review checklist: Every diff steps applied. Engine prompts and Scripts sections applied: every git call runs in the code repo from `code-repo`; there is no destructive step.
- UI inspection did not run: `commands.preview` is empty and the change has no UI.
- I ran no tests (acceptance-owned), only `commands.lint`.

## Spec gaps

- Criterion 5 says the unknown-command error exits 1 "with a stderr line that names `discovery.py`". Scope item 1 pins that error as `unknown command: <cmd>`, and item 2 says the port fixes no `.sh` behavior. The port (and the model's `unknown-command` transition) prints `unknown command: frobnicate`, with no script name. The ticket must decide one of two things. Either criterion 5 is reworded so that only the usage errors name `discovery.py` and the unknown-command error exits 1 with `unknown command: <cmd>`, or the message changes to name the script, which overrides "fixes no `.sh` behavior". Scope already pins the text, so the reword is the consistent choice. [mechanical]

## Verdict

verdict: NEEDS_SPEC
tip: 3ab5ce6bc8b00983c94aec114bb3b47c12fc8b52
