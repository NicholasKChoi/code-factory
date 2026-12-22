# ENG-277 review 6

- Branch `eng-277-port-merge-message`, tip `9e0abb2f74d998f1bfb316342f5833947b126931`, base `origin/main` 0e8336a309514a54f8bae3713463d3d0242f6799 (not stacked). Full review (first review of this ticket).
- Scratch: `review-eng-277-port-merge-message`.

## Blocking findings

None.

## Acceptance criteria

1. Model loads, passes for both `sh` and `py`, `origin.commit` is the base tip: **pass**. `models/merge-message.json:3` pins `0e8336a3...`, the PR base. `scripts/merge-message.sh` is deleted, so the `sh` impl runs the history copy. The implementer's record shows 50/50 passing (25 transitions x 2 impls). I did not run it (review runs no acceptance tests).
2. (respec 1) Every exit code, every `fail` step name, and `clean`'s removal failure has a transition: **pass**. The base `.sh` passes these step names: PR read, title check, project profile read, task graph read, graph row lookup, ticket read, merge risk read, body build, counter call, write. Each has a transition (`gh-fails-prepare`, `empty-title-prepare`, `no-profile-prepare`, `no-graph-prepare`, `no-row-prepare`, `no-ticket-file-prepare`, `no-risk-prepare`, `ticket-bytes-prepare`, `counter-fails-prepare`, `reports-readonly-prepare`). `stuck-bodies-clean` covers the clean failure. Exits 0, 1, and 2 are all used.
3. prepare squash/merge output and body, rebase writes nothing, clean removes only matching files, existing cases unchanged: **pass**. The `test_merge_message.py` diff changes only the script path, the interpreter in `prepare_utf8`, the `plugin.py` copies, the header source (docstring, same substrings), and the allow rule form. All of these are allowed by Scope item 3. No assertion changed.
4. Usage errors exit 2, stderr names `merge-message.py`, no gh call, no file: **pass**. The model's usage transitions match `{script}` against the `.py` name and require empty stdout. `test_usage_errors_exit_2_without_calling_gh` checks for no gh call and an empty reports dir.
5. The body path comes from `next`, and the counter failures name `next.py`: **pass**. Covered by `test_the_counter_is_next_py_called_with_the_report_arguments` and `test_a_failed_counter_names_next_py` (both texts). The model pattern is `next\.py exited [0-9]+` only. `merge-message.py:186` goes through `plugin.script_cmd("next", ...)`.
6. `/dev/full` write failure: **pass**. The `partial write` row of `test_failures_exit_1_and_leave_no_body_file`; `merge-message.py:208-215` removes the file.
7. `merge.sh` goes through the `.py`, and its fallback names `merge-message.py`: **pass** by reading. `scripts/merge.sh:187,196,199`. `test_merge.py` runs the live scripts dir, where only the `.py` exists. I found no reader of the old fallback texts.
8. `manage.md` and `upgrade.md` no longer name `merge-message.sh`, and both manage.md calls use `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.py"`: **pass**. `manage.md:373,657`, `upgrade.md:57`.
9. `.sh` gone, `script_cmd` resolves the `.py`, and `allow.py --print` lists only the python3 rule: **pass** by probe. `plugin.script_cmd('merge-message','x')` returned the `.py`. `allow.py --print` lists `Bash(python3 .../merge-message.py *)` and no `bash .../merge-message.sh` rule. No test in the diff calls `script_cmd("merge-message")` or asserts that the bash rule is absent (`MergeMessageAllowTest` checks only that the python3 rule is present). That test belongs to acceptance-test.
10. Missing-model check, allow coverage, load budget, lint: **pass**. `commands.lint` ran clean in the scratch (shellcheck not installed, skipped with its note). The implementer's record shows `test_modelcheck` passing.
11. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Merging stays gated: holds. `merge-message.py` calls only `gh pr view` (`:176`). There is no create, ready, or merge call.
- Rules agree across agents: holds. The only remaining mentions in agents/commands/pipelines/references/docs are the extension-less `merge-message` sentences at `upgrade.md:40,49`, which the ticket keeps.
- Plugin paths stay portable: holds. Both manage.md calls use `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: not touched (no REPO.md, state format, or template change).

## Spec checklist

- Key surfaces: no CONTEXT.md surface changed.
- Out of scope: the diff does not touch migrations, `allow.*`, the porting of `merge.sh`, the message content, or `next`.
- No invented constants. `127` (gh missing) and `2` (next missing) reproduce what bash and python3 exit in those cases.
- No new `gh pr create/ready/merge`.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-277-implementer-5.md` printed only `skipped tests/acceptance/models/merge-message.json: unrecognized test file kind` and exited 0, with the hash current. No acceptance-test report exists, so I passed no `--skip-hash` or `--skip-item`. The diff adds no `test_` method, row, or assertion. The model test defines only state, predicate, and input methods. The edits to `test_merge_message.py` are setup and path changes.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

1. **Signal exit code differs from the `.sh`** (`scripts/merge-message.py:180,191`). A `gh` killed by a signal gives a negative `returncode`. Reproduced with a stub `gh` that does `kill -TERM $$`: the archived `.sh` prints `#12: PR read failed: gh pr view exited 143`, the port prints `... exited -15`. `next.py` has the same issue. Only an outside kill of the child alone produces this, and no reader parses the number. The sibling ports (`control.py`, `run-pass.py`) also print the raw `returncode`. BACKLOG follow-up: map `-n` to `128+n`.
2. **The body-build traceback is gone from stderr.** In the `.sh`, an unexpected exception in the embedded builder printed a Python traceback to stderr before the `body build failed` line. `merge.sh` captures `2>&1` and takes `first_line`, so its declined text was `merge-failed: Traceback (most recent call last):`. With the port it is `merge-failed: #12: body build failed: python3 exited 1`. The model hides this difference with its `sitecustomize` excepthook (the implementer lists it under Quirks). Reaching it in production needs a non-UTF-8 ticket file, a lone-surrogate title, or a non-UTF-8 trailer, which no producer writes. The change is an improvement, but the design says stderr stays unchanged. Owner or tech-lead may want to note it.
3. **Kept quirk: `clean` exits 0 when `reports/` cannot be listed** (`merge-message.py:228-239`, the same as the `.sh` nullglob). The glob finds nothing, so exit 0 even though merge-body files may remain. The header says exit 0 means "clean left no merge-body file of the PR". BACKLOG follow-up.
4. `tests/acceptance/test_merge_message.py:9`: `import sys` is inserted before `import subprocess`, which breaks the file's alphabetical import order.
5. `merge-message.py:122`: `import mdtable` inside `build` keeps an import failure as a `body build` failure, matching the `.sh`. A reader may hoist it. A short comment would stop that.

## Coverage

- Reviewed: `scripts/merge-message.py` (line by line against `git show origin/main:scripts/merge-message.sh`), `scripts/merge.sh`, `commands/manage.md`, `commands/upgrade.md`, `tests/acceptance/models/merge-message.json`, `tests/acceptance/test_merge_message_model.py`, `tests/acceptance/test_merge_message.py`. Siblings compared: `test_decided_model.py` (model test shape), `scripts/control.py:82` and `run-pass.py:1030` (returncode handling), `plugin.py` (`script_cmd` contract).
- REPO.md Review checklist: Every diff (no REPO.md field change; rules agree, grep done), Engine prompts (manage.md and upgrade.md call lines), Scripts (usage header matches parsing; no git commands; no systemd reliance; clean's removal is decided by glob plus exact regex). No Bot or Hook paths touched.
- Not run: acceptance tests, the model test, `commands.unit` (review runs none). UI inspection: not applicable (`commands.preview` empty, no UI).

## Verdict

verdict: APPROVE
tip: 9e0abb2f74d998f1bfb316342f5833947b126931
