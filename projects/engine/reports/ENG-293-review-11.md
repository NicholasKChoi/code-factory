# ENG-293 review 11

- Branch `eng-293-port-discovery`, tip 3ab5ce6bc8b00983c94aec114bb3b47c12fc8b52. Task base 5351180519d178bd78d64707de780835537982d9, the merge-base with `origin/main`. `origin/main` has since moved to 87df98d.
- Full review after Re-spec 2. The tip is the one review 6 reviewed (NEEDS_SPEC), and no commit has landed since, so review 6's text finding is still open.
- Implementer reports read: `ENG-293-implementer-5.md`, `-9.md`, and `-10.md`. No acceptance-test report exists for this ticket.

## Blocking findings

- `agents/discovery.md:75` - contract (text) - the `uncovered` call line is `` `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py uncovered "$FACTORY_DIR" <issue watermark>` prints: ``, with the plugin path unquoted.
  - Why it matters: criterion 12 and Scope item 3 (Prompts) require every prompt call line for the script to use the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py"` form, which `pipelines/discovery.md:20` already uses. The allow rules accept both forms, so nothing breaks at runtime, but the criterion fails as written. This was review 6's finding, and the tip has not changed since.
  - Direction: replace that backticked span on line 75 with exactly `` `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py" uncovered "$FACTORY_DIR" <issue watermark>` prints: ``.
  - Facts kept: the `python3` interpreter, the `uncovered` subcommand, the `"$FACTORY_DIR"` argument, the `<issue watermark>` argument, and the trailing `prints:`.

## Acceptance criteria

1. **Pass.** The model passes for `sh` on the live `.sh`, for both impls after the port, and `origin.commit` is the base tip.
   - Commit `c15a17d` adds only the model and its test.
   - `origin.path` is `scripts/discovery.sh` and `origin.commit` is `5351180`, the task base.
   - The implementer's record shows 139/139 transitions for both impls, covering each Scope item 1 case. I re-read the cases listed in review 6.
   - When the branch is rebased onto the moved `origin/main`, `origin.commit` will no longer be the PR base tip (see Non-blocking notes).
2. **Pass.** `due` order, exit codes, the docs SHA gate, and the standalone mark and gh-failure checks.
   - The `due-*` transitions cover them.
   - The record has breaks for `> mark` -> `> 0`, "failing gh counts as due", and the SHA gate removed or always skipped. Each fails at modelcheck.py:375.
3. **Pass.** `record --sha` with an abbreviated rev stamps the full SHA, and `record` without `--sha` stamps the base SHA.
   - A bad rev or a bad mark exits 1 and leaves the `garbage` state text byte-identical. The `record-*` transitions check this, and the record has the "failed record writes `{}` first" break.
4. **Pass.** `uncovered` prints ascending, ignores `abc#4` and `#410`, and the gh-failure message names `discovery.py`.
   - Covered by `input_uncovered_lists` and the `^{script} uncovered: gh failed: ` pattern.
   - `discovery.py:136` and `:139` print the message with `NAME`.
5. **Pass** (as re-specced). A missing REPO.md exits 2 for `due`, `record`, `base`, and `uncovered`, and the usage errors exit 1 naming `discovery.py`.
   - The four `*-no-repo-md` transitions cover the exit 2.
   - `discovery.py:35`, `:36`, and `:130` name the script in the usage errors.
   - An unknown command exits 1 with `unknown command: <cmd>` (`discovery.py:123`; the model pins `^unknown command: frobnicate$`).
   - The record has the "missing REPO.md exits 1" break.
6. **Pass.** With `scripts/discovery.sh` gone the missing-model check passes, and `test_discovery_model.py:292` asserts the `.sh` is absent and the `.py` present.
   - That test's breaks are recorded and fail at `:293` and `:294`.
7. **Pass.** Shebang, docstring, no exec bit needed, and `code-repo` found through `plugin.script_cmd`.
   - Tests: `test_discovery.py:274`, `:280`, and `:293`.
   - Code: `discovery.py:1` (shebang) and `:162` (`plugin.script_cmd`).
8. **Pass.** `drive-loop.sh:670` calls `python3 "$plugin_root/scripts/discovery.py" due`, and `:674` logs the `.py` line.
   - `test_drive_loop.py:1480` expects `discovery.py due exited 2`, which the base's `.sh` line fails.
9. **Pass.** `plugin_files` at `drive-loop.sh:156` lists `discovery.py`.
   - `LITERAL` at `test_drive_loop.py:1996` feeds the removal loops.
   - `PluginUpdateRequestTest.end` removes `discovery.py`.
10. **Unverified.** `next.py:312` already calls through `script_cmd`, so no call edit was needed. Only its docstring changed (`next.py:67-68`).
    - The diff has no test of the `discover` pick in a fake root that holds only `discovery.py`.
    - This is a Feature ticket, so acceptance-test owns that test.
11. **Pass.** `git grep "due exited"` over `scripts`, `bot`, `hooks`, and `tests` finds only the producer (`drive-loop.sh:66` and `:674`) and the test's expected line (`test_drive_loop.py:1480`). No reader parses the line.
12. **Fail.** No statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, or `README.md` names `discovery.sh` (`git grep`; the only remaining hits are the model's `origin.path` and the test that asserts the file is gone).
    - However, `agents/discovery.md:75` is not in the quoted call form (blocking finding above).
13. **Pass.** Every pre-existing test edit is a file-name, call-line, or message-name change, and `commands.lint` is clean.
    - The edited tests are `test_discovery.py` (run paths), `test_drive_loop.py` (`LITERAL`, the expected log line, and `end`'s removal), and `test_allow_coverage.py:154-155` (see note 1).
    - I ran `commands.lint`, which covers `bash -n`, `py_compile`, shellcheck, `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), and `migration-check.py`. It exited 0.
14. **Pass.** No INVARIANTS.md regressions (see Invariants touched).

## Invariants touched

- **Rules agree across agents: holds.** `manage.md`, `upgrade.md`, `pipelines/discovery.md`, and `agents/discovery.md` all name `discovery.py`. The quoting finding is a form difference, not a disagreement about the rule.
- **Merging stays gated: holds.** The diff adds no `gh pr` call.
- **Plugin paths stay portable: holds.** Every call line keeps `${CLAUDE_PLUGIN_ROOT}`.
- **State upgrades are never skipped: not touched.** The `discovery.json` format, the REPO.md fields, and the templates are unchanged.
- **No owner answer is lost: not touched.** The diff makes no `bot/` change.

## Port fidelity (correctness trace)

I diffed the heredoc body of the base `discovery.sh` against `discovery.py:39-157`, ignoring whitespace. The only differences are:
- the function wrapping;
- `repo` and `d` passed as arguments;
- the `NAME` and `USAGE` substitutions in messages.

The wrapper port keeps the base's order and results:
1. The usage check runs first and exits 1.
2. `code-repo` runs next. When it is missing, the script exits 2, as `python3` on a missing file did under `set -e`. When it fails, the script exits with code-repo's own code.
3. The `baseBranch` read takes the first line that matches `^baseBranch:` (`re.match` anchors as `sed` did). An empty value becomes `main`, and an unreadable file exits 2.
4. Only `due` runs the fetch. Its output is discarded and its failure ignored.
5. The SHA comes from `origin/<base>`, else `<base>`, else empty.
6. `main` returns 0 after a successful `record`, `base`, or `uncovered`.

The docstring's new Exit 2 sentence (`discovery.py:21-22`) matches `base_branch` and `code_repo`. I found no inversion or off-by-one.

## Mutation-record check

- I ran `mutation-items.sh check` over task base 5351180 with all three implementer reports. It exited 0 with no item lines, so the record hash in `-10.md` is current.
  - It printed `skipped tests/acceptance/models/discovery.json: unrecognized test file kind`. The model's breaks are recorded per transition in `-10.md`, and I judged them by reading.
- I read the claim rows for `test_discovery.py:274`, `:280`, `:286`, and `:293`, and for `test_discovery_model.py:292`. Each failing line is the assertion that checks its claim.
- Each test's resolver claim has a rejected-alternative break: a fixed neighbor path for `code-repo`.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so I skipped this section.

## Non-blocking notes

1. `tests/acceptance/test_allow_coverage.py:154-155`: the edit changes only the synthetic call lines.
   - Without it, the deleted `.sh` stops `allow.py` from emitting the `.sh` rule and the test goes red.
   - This conflicts with Scope's "stay as they are", but the edit keeps every assertion and follows the earlier ports' precedent. I accept it, as review 6 did.
2. `origin/main` moved two commits past the task base (the `checks-evidence` and `migrate-state` ports). Both commits touch `commands/upgrade.md`, near the line this branch edits (`:58`), so the rebase may need a mechanical resolve.
   - After the rebase, the PR base will no longer be `origin.commit` (5351180). The ticket says `origin.commit` "is the PR base", so whoever rebases should decide whether to refresh it.
3. `REPO.md` `exemplars` still lists `scripts/discovery.sh`, which this branch deletes. That is state, not code, so it needs a post-merge repoint by the manager or retro.
4. `discovery.py:166` and `:204`: the `code-repo` and `git fetch` subprocesses have no timeout, unlike the sibling `link.py:137`. The `.sh` had none either, and the ticket pins "the same timeouts", so this is a candidate follow-up.
5. This behavior is inherited and already listed as a `[follow-up ENG-293]` item: a non-object `discovery.json` crashes `due` with exit 1, which `drive-loop.sh` reads as "not due".

## Coverage

- **Files reviewed:** the whole diff (13 files). Context files: `scripts/plugin.py`, `scripts/link.py`, the base `scripts/discovery.sh`, and the header and selected transitions of the model JSON.
- **Commands run:** `commands.lint` (clean) and `mutation-items.sh check` (clean). I ran no acceptance tests.
- **Review checklist:**
  - Every diff: the reader grep for `discovery.sh` and `due exited` across the tree is clean. No REPO.md field or state format changed, so no migration is needed. Plugin paths use `${CLAUDE_PLUGIN_ROOT}`.
  - Engine prompts: the call lines run in the discovery agent and pipeline with `FACTORY_DIR`, which their launches provide.
  - Scripts: the usage header matches the argument parsing and exit codes. Every git call runs in the code repo that `code-repo` resolves. The diff has no destructive step.
- **UI inspection:** did not run. `commands.preview` is empty, and the change has no UI.
- **LSP:** not available.

## Required fixes

- [ ] agents/discovery.md:75 - (text) replace the backticked call with exactly `` `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/discovery.py" uncovered "$FACTORY_DIR" <issue watermark>` prints: `` (keeps `python3`, `uncovered`, `"$FACTORY_DIR"`, `<issue watermark>`, and the trailing `prints:`)

## Verdict

verdict: REQUEST_CHANGES
tip: 3ab5ce6bc8b00983c94aec114bb3b47c12fc8b52
text-only: yes
