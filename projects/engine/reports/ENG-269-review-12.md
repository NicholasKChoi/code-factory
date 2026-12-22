# ENG-269 review 12

- Branch `eng-269-port-code-repo`, tip `958dc13ba5019398ec7c692f33fa6c8d3c256ac6`, base `origin/main` 5defc1a (one commit).
- Full review (first review of this ticket; no delta).
- Scratch: `review-eng-269-port-code-repo`.

## Blocking findings

None.

## Acceptance criteria

1. **pass.** `models/code-repo.json` has `origin.commit` 5defc1afe077..., which is the PR base (`git rev-parse origin/main`).
   - The model covers each Scope item 1 case: config set, empty, absent, and spaced; worktree and cwd inputs; outside and missing paths with exit 128.
   - `exits` is `[0, 128]`, matching the docstring's `Exit 128:` line.
   - The implementer recorded 10/10 `sh` transitions on the live `.sh` before the `.py` existed, then 21/21.
2. **pass.** Transitions `no-config-worktree` and `empty-config-worktree` expect `^/.+/code$` from `<root>/linked`. `config-*` expects the stored value.
   - The implementer's breaks (config ignored, `if config.returncode != 0`, `--show-toplevel`) each failed a model transition.
3. **pass.** The `outside` and `missing` transitions expect empty stdout, `^fatal: ` on stderr, and exit 128. `spaced-config-*` expects `^  /cf-model/spaced  $`.
   - The breaks (`.strip()`, and `print("."); return 0`) failed those transitions.
4. **pass.** `scripts/code-repo.sh` is deleted, and `code-repo` is in modelcheck.py's expected-model list (line 26). `ModelOriginTest` (`test_code_repo_model.py:82-84`) asserts the `.sh` is absent and the `.py` exists.
5. **pass.** `test_code_repo.py:78-87` asserts the shebang, that the docstring names `.py` and not `.sh`, that the file has no exec bit, and a successful run. The file mode is 0644.
6. **pass**, by the implementer's caller-coverage table. Each of the seven callers' `.sh` call-line reverts failed a named test:
   - checkout: `test_checkout.py:2123`
   - discovery: `test_discovery.py:49`
   - drive-loop: `test_drive_loop.py:309`
   - lock: `test_lock.py:112`
   - locate: `test_locate.py:42`
   - pull-main: `test_pull_main.py:51`
   - upgrade-plan: `test_upgrade_plan.py:76`

   Each of those tests runs the caller through its code-repo call.
7. **pass.** `LITERAL` in `test_drive_loop.py:1996` names `code-repo.py`, and `PluginUpdateTest` removes each literal file. The base list fails the row at `test_drive_loop.py:2139`, because the loop stops at start with "incomplete: code-repo.sh is missing" instead of `plugin-updated`.
8. **pass.** `reconcile.py:181` raises `ReadFailed("code-repo.py: ...")`, and `test_code_repo.py:109` asserts the prefix.
   - Grep of `scripts/`, `bot/`, and `tests/` for `code-repo.sh:` or `read failed` parsers: none parses the name.
   - `run-pass.py` `PORTED` gains `code-repo`, as design "Script names in other scripts' output" requires.
9. **pass** (text). Grep of `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, and `README.md` finds no `code-repo.sh`. The three prompt call lines (`agents/spec-gate.md:38`, `agents/ticket.md:300`, `commands/manage.md:435`) use `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.py" "$PROJECT_DIR"`.
10. **pass** (text). `docs/guide.md:157-164` is unchanged and still true of `code-repo.py`:
    - config first (`main`, lines 16-19), then the parent of `--git-common-dir`;
    - empty stdout on failure, with git's stderr passed through (the `rev-parse` call does not capture stderr);
    - non-zero exit (`return common.returncode`);
    - no file extension given.
11. **pass.** Each pre-existing test edit is a file-name or call-line change under Scope item 3's test rule. Two edits go beyond a rename (see Non-blocking notes):
    - The `test_run_pass.py` `stale-body` row is added.
    - `test_allow_coverage.py`'s two edits are permitted because both tests fail once the `.sh` is gone.

    `commands.lint` ran in the scratch: bash -n, py_compile, shellcheck (present at /usr/bin/shellcheck), test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check (exit 0) all passed.
12. **pass.** No INVARIANTS.md regressions; see the next section.

## Invariants touched

- **Rules agree across agents:** holds. All three prompt call lines and the `commands/upgrade.md` allow-cost entry name `code-repo.py` the same way, and no other statement in `agents/`, `commands/`, `pipelines/`, or `references/` names the script.
- **Plugin paths stay portable:** holds. The call lines keep `${CLAUDE_PLUGIN_ROOT}`.
- **State upgrades are never skipped:** holds. `scripts/init-state.sh` changes only a header comment, with no field, format, or layout change.
- **Merging stays gated:** holds. No `gh pr` call was added.
- **No owner answer is lost:** holds. No bot code changed; only the `bot/tests/test_discord.py` copy list changed.

## Spec-checklist and repo checklist

- Contracts and Key surfaces: no key surface changed. Names follow the design: `ModelCase`, `models/code-repo.json`, and `code-repo.py`.
- Scope: nothing out of scope was done. Migrations and the allow table are untouched, the exit code is unchanged, and no other caller was ported.
- Open questions: none.
- Every diff: no REPO.md field or state format change.
- Scripts:
  - The usage header matches the parsing: an empty or absent argument means the cwd (`argv[0] if argv and argv[0] else "."`, like `${1:-$PWD}`).
  - Exits 0 and 128 match the header.
  - Each shell caller keeps its `$(...)` capture and its `2>/dev/null`/`||` handling (diffed line by line).
  - No destructive step was added.
- Port equivalence probe (`/tmp/claude/review-ENG-269`): the `.py` and the base `.sh` print the same for a path at a `.git` dir and for an empty argument.
  - The `.py` strips trailing newlines from the config value with `rstrip("\n")`, which matches `$(...)`.
  - `os.path.dirname` matches `dirname` for the absolute common-dir forms git prints.

## Bot reconciliation

REPO.md has no `reviewBot` block, so no bot ran.

## Non-blocking notes

- `tests/acceptance/test_run_pass.py:1017`: the added `("stale-body", 5, "stale-body.sh")` row goes past a pure rename. The implementer flagged it.
  - It is needed: once the `code-repo` row flips to `.py`, the test name's "only once ported" claim would have no unported control.
  - The record's "run-pass control" break (`what = f"{name}.py"` always) fails it.
  - When `stale-body` is ported, that row must move to another unported callee.
- `tests/acceptance/test_allow_coverage.py:180`: the rule literal changed in a setup line, so mutation-items.sh lists no item for it.
  - It can fail: it does if `allow.py` stops emitting the `code-repo` rule.
- Shell callers run from the bot or systemd (`lock.sh` via `bot/run.py`) now find `python3` on PATH where they used to find `bash`. This is the design's calling convention and the ticket's stated assumption; `/usr/bin` is on systemd's default PATH.
- `scripts/code-repo.py` raises a traceback (exit 1) if `git` is not on PATH, where the `.sh` exited 127. Production cannot reach this, since every caller already needs git.
- Out-of-scope finding, confirmed: `tests/acceptance/test_code_repo.py` `test_allow_exits_non_zero_and_writes_no_settings_file` (around line 96) still runs `scripts/allow.sh`, which no longer exists. It passes on bash's 127 and never reaches allow's code-repo call. This is pre-existing and untouched by the diff, so it belongs in a BACKLOG follow-up.
- Out-of-scope finding (implementer's, not traced here): `run-pass.py` `PORTED` lacks `batch-risk`, which is already ported, so a failed `self.script("batch-risk", ...)` with `check=True` would name `batch-risk.sh`.

## Coverage

- Reviewed the whole diff (28 files).
- Read against the code at the tip:
  - `scripts/run-pass.py` `script`/`sh` (lines 236-253);
  - `tests/acceptance/fixture.py` template handling;
  - the sibling ports `batch-risk.py` and `required-checks.py`;
  - the sibling model tests `test_batch_risk_model.py` and `ModelOriginTest` in the other models;
  - `docs/guide.md` "Where state lives";
  - the base callers `hooks/register.ts:62`, `scripts/link.py:135`, and `reconcile.py:179`, which already go through the resolver.
- `mutation-items.sh check` over the full range with `ENG-269-implementer-11.md` printed no problems. The record hash `0d6dedc93dc0f04e` is current. It skipped `models/code-repo.json` as an unrecognized kind; the model transitions are covered by the implementer's criterion-break table.
- I read each item's failing line, and each is the item's own assertion.
- The claim rows for `test_code_repo.py:78` and `test_code_repo_model.py:82` are present, and each failing line checks its claim.
- Not run, per the role: acceptance tests, the model tests, and the bot tests. discord.py is absent locally, so the `bot/tests/test_discord.py` copy-list edit is exercised only in CI.
- No UI inspection: `commands.preview` is empty and the diff has no browser UI.
- No REVIEW.md exists at the repo root.

## Verdict
verdict: APPROVE
tip: 958dc13ba5019398ec7c692f33fa6c8d3c256ac6
