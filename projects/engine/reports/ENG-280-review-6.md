# ENG-280 review 6

- Ticket: ENG-280 (Port merge.sh to merge.py), Feature, high risk, Milestone M7
- Branch `eng-280-port-merge`, tip 424c6c12bc633b53244b2cce6e8624d2d71c6950, base `origin/main` f04bd5d8268c5ed5bad76cb76831b33077750831 (not stacked)
- Full review (first review of this ticket; no delta mode)

## Blocking findings

None.

## Acceptance criteria

1. Model test passes for live `merge.py` and old `merge.sh` from `origin.commit`; model loads, is total, uses every documented exit: **pass**. `origin.commit` f04bd5d is the PR base (design Behavior rule "port of `<name>`"). I checked totality by reading: 49 inputs with one `idle` transition each, the 11 other states each `impossible` on `*`, every state reachable from `idle`, and exits 0/1/2/3/4 all used (1 is `refresh-view-fails`, 4 is `qualify-off`). The run result comes from the implementer's record (99 OK). Review runs no acceptance tests.
2. Argument errors exit 2, name `merge.py`, make no gh call, write no file: **pass**. The model's `usage-*` transitions cover count, method, pin, admin, class, head, both repo forms, `pr` 0/`12a`/`x`, trailer and detail line breaks, checks CR, missing project dir (run and open), and both refresh variables. Each ends in `=` from `idle`, and `is_idle` compares the gh log and every file of the three projects. The `{script}` patterns check the name. `check_args` (merge.py:190-200) runs the per-subcommand checks, then the pr check, then the project-dir check, in the `.sh` order, all before any call.
3. `run` order (ready before merge; no merge after a base-read, baseBranch, mismatch, or ready failure): **pass**. merge.py:269-287. The model states `base-read` and `ready-refused` are exact call lists, and `test_merge.py:146` covers the rows.
4. Pin, `--admin` only for `true`, subject/body only when both printed, values as one argument: **pass**. merge.py:282-286 builds a list with no shell. Model `MERGE` checks the argv with TITLE holding quotes and `$(...)`. `test_merge.py:76` checks no `--admin` for false and no subject/body for rebase. The kept-body states check the trailer with `$(id)` unchanged in the body.
5. Clean once after a successful prepare, after merge and after each decline, never after a prepare failure; a failed clean adds `issue:` and keeps the exit: **pass**. merge.py:253-264 and 294-295: the prepare-failure path returns before `clean`. Model `run-clean-fails` (exit 0) and `run-merge-and-clean-fail` (exit 3) cover the failed clean, and `test_merge.py:113` rows 2-3 cover it too.
6. Failed merge: first stderr line, head-moved note only for a non-prefix head, one merge call: **pass**. merge.py:288-293, `test_merge.py:93/103/108`, model `run-merge-fails` and `run-head-moved`.
7. qualify/open/refresh hand-off exits and output unchanged; runs without the exec bit: **pass**. `os.execv` through `plugin.script_cmd` (merge.py:310-312). Model covers qualify 0/3/4 (plus 2), open 0 (plus 2), and refresh 0/1. `scripts/merge.py` is mode 100644 in git, and every test runs it through `sys.executable`.
8. `decline` prints the old lines per class and drops a faked head with the `issue:` line, exit 0: **pass**. Model `decline-*` and the existing `MergeDeclineTest`/`MergeDeclineHeadTest` cover it.
9. automerge/refresh error lines name `merge.py`; prepare/clean texts name `merge-message.py`: **pass**. automerge.py:229,264 and refresh.py:185 are read by model `qualify-checks-none`, `open-unreadable`, and `refresh-skip` (`{script}`). `test_merge.py:113` reads the merge-message texts.
10. `merge.sh` gone and `merge.py` present; allow `--with-merge` writes the `merge.py` rule and no `merge.sh` rule; the `--without` assertions still fail on any merge rule: **pass**. `test_merge_model.py:268`, `test_checkout.py:2087/2103/2111`, `test_allow.py:116`.
11. No prompt or doc names `merge.sh`; call lines use `python3` and `${CLAUDE_PLUGIN_ROOT}`: **pass**. A grep of the tree at the tip finds `merge.sh` only in `migrations/` (frozen), `test_python_allow_rules_migration.py` (excluded by Re-spec 1), `models/merge.json` `origin.path`, and two absence assertions.
12. Existing tests keep their expected values apart from the name; load budget, allow coverage, and lint pass: **pass**. I ran `commands.lint` myself; results under Linter.
13. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- **Merging stays gated** (`scripts/**`, `commands/manage.md`): holds. `gh pr ready` and `gh pr merge` are called only in `Run.main` (merge.py:278, 287), which is reached only through `run` after `check_args`. No new opener, readier, or merger. The `allow` merge rule is still written only under `--with-merge` (`test_checkout.py:2103` now also checks the absence of `merge.py`).
- **Rules agree across agents** (`commands/**`, `references/**`): holds. Every prose and call mention in manage.md, prs.md, merge.md, init.md, and upgrade.md names `merge.py`. The Denied-call example rule matches what `allow.py` writes (`Bash(python3 <root>/scripts/merge.py *)`).
- **Plugin paths stay portable**: holds. Every call line is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge.py" ...`.
- **State upgrades are never skipped**: none of its paths are touched. No REPO.md field or state format changes.

## Contract checks

- The module docstring matches the `merge.sh` header (lines 2-111) byte for byte after `merge.sh` -> `merge.py`. I checked this by diffing the stripped header against the docstring.
- Spec-checklist: Key surfaces are unaffected. Nothing out of scope is implemented. No open questions in PROJECT.md. The gh-call item holds (above). The `${CLAUDE_PLUGIN_ROOT}` item holds.
- Pre-existing test edits (`test_merge.py`, `test_automerge.py`, `test_next.py`, `test_allow.py`, `test_checkout.py`, `test_gate.py`, `test_babysit.py`, `test_open_pr.py`) change only the script name or interpreter word, under Scope item 6. `test_checkout.py:2103` adds a `merge.py` absence check, as item 6 requires. `test_plugin_callers.py` `plugin_with` changes only setup: each callee now exists only in its `.<form>` file. Its rows and assertions are unchanged. This is allowed by item 6's rule for other tests that name the script.
- `test_python_allow_rules_migration.py` is untouched (Re-spec 1).
- Mutation record: I ran `mutation-items.sh check <task checkout> origin/main ENG-280-implementer-5.md`. Exit 0, nothing missing, and the hash is current. It printed one informational skip (`models/merge.json: unrecognized test file kind`). I read the claim rows:
  - `test_automerge.py:535`: "pin ... is qualify's pin" and "from the live head" (the rejected alternative is the recorded head).
  - `test_merge.py:108`: the equality-vs-prefix alternative.
  - `test_merge.py:113`: the prepare and clean claims, each with an old-name break failing at :130.
  - `test_merge_model.py:268`.
  Each failing line is the item's own assertion, and no test or code changed after the record (one commit, tip equals the recorded tip).

## Linter

`commands.lint` in the scratch: `bash -n`, `py_compile`, shellcheck (installed, ran), `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), `migration-check.sh` (exit 0). No issues.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- **Class check is stricter than the `.sh`.** At merge.py:165, `cls in CLASSES` is stricter than the `.sh`'s `[[ " $CLASSES " == *" $class "* ]]`. I reproduced it: `merge.sh decline <p> 12 "risk gate"` prints `needs-you: #12 not auto-merged: risk gate` and exits 0, while `merge.py` exits 2 with `unknown class: risk gate`. This is a `.sh` quirk the port does not keep (design: "The ports keep every `.sh` quirk"), and the model does not record it. No production caller can send a multi-word class: the only `decline` call (prs.md, Failed merge) passes the literal `merge-failed`, and automerge imports `declines` directly. That makes it a note, not a finding. The stricter behavior matches the header's `<class>` list. Suggest a BACKLOG `[follow-up]` naming the `.sh` quirk, or accept the change.
- **`os.execv` instead of `os.execvp`.** `hand_off` (merge.py:310-312) uses `os.execv`, but `plugin.py:66` uses `os.execvp`. If `script_cmd` ever returned its `.sh` form (`["bash", ...]`), `execv` would fail because it does not search PATH. That cannot happen today, since `automerge.py` and `refresh.py` exist only as `.py`. `os.execvp` would match the sibling.
- **Follow-ups not filed.** The implementer's two out-of-scope findings were not written to BACKLOG.md. The ticket's Scope item 1 says quirks go to BACKLOG.md as `[follow-up]`, and the implementer cannot write the state dir. The manager should file:
  - `run` rejects only `\n` in a trailer, while `merge-message.py prepare` also rejects `\r`. A trailer holding `\r` becomes a `merge-failed` decline (exit 3) instead of a usage error.
  - The gh calls have no timeout.
- **Byte decoding differs.** `output` decodes gh and merge-message bytes with `errors="replace"`, while bash passed raw bytes through. Invalid UTF-8 in a gh error line would print U+FFFD instead of the raw byte. This is cosmetic and only affects the decline detail.

## Coverage

- Reviewed in full:
  - `scripts/merge.py`, compared line by line against `origin/main:scripts/merge.sh`: argument order, `first_line`, `$(...)` newline stripping, `sed` field extraction, base read, `baseBranch` read, ready, merge argv, head-prefix check, clean paths.
  - `tests/acceptance/models/merge.json` and `tests/acceptance/test_merge_model.py`.
  - The `test_merge.py` additions.
  - Every renamed test hunk.
  - The `automerge.py`, `refresh.py`, `declines.py`, `gate.py`, `babysit.py`, and `open-pr.py` mention edits.
  - The prompt hunks in `commands/manage.md`, `commands/init.md`, `commands/upgrade.md`, `references/manage/prs.md`, and `references/manage/merge.md`.
- Searched the whole tip for `merge.sh`, and for parsers of `merge.(sh|py) (qualify|open|refresh):` lines in scripts, bot, and hooks. No reader parses them.
- REPO.md Review checklist:
  - Every diff: no REPO.md field or state format change, plugin paths hold, rules agree.
  - Scripts: the usage header matches the parsing. No git commands. Not run under systemd or the bot. No staging. No destructive steps.
  - Engine prompts: each changed call line is run by the manager and matches the `allow.py` rule.
- LSP was not available. I found callers by grep (`script_cmd("merge"`, `printed("merge")` via gate/babysit/open-pr, prompts).
- Not run: the acceptance suite and the model test (acceptance-test's job). Criterion 1's run result rests on the implementer's record.
- No UI inspection: there is no UI in the diff, and `commands.preview` is empty.

## Verdict
verdict: APPROVE
tip: 424c6c12bc633b53244b2cce6e8624d2d71c6950
