# ENG-280: Port merge.sh to merge.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**`; `merge run` readies and merges PRs, so the port must keep it callable only with the arguments the manager passes after a `qualified` line, and add no path that opens, un-drafts, or merges a PR elsewhere); Rules agree across agents (prompts that name the script change); Plugin paths stay portable (call lines stay `${CLAUDE_PLUGIN_ROOT}/...`)
- **Unverified assumptions**: `gh pr ready`, `gh pr merge --match-head-commit`, and `gh pr view --json baseRefName|headRefOid` print the failure reason on stderr and exit non-zero on failure, which the tests only fake with a stub `gh`; `subprocess` passes each list element to `gh` as one argument with no shell involved; the old `.sh` at the pinned commit finds its sibling scripts through its own location (the model checker relies on this)
- **LOC estimate**: 220 (`scripts/merge.py`: argument validation per subcommand, `run`, `decline`, hand-off to `automerge.py` and `refresh.py`; the docstring, tests, model, and prompt edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-277
- **On merge**: none
- **Source**: `design/M7.md` Behavior rules "port of `<name>`", criteria M7.1, M7.2, M7.6; `plans/M7.md` row Q and Design question Q1

## Context

`scripts/merge.sh` is Auto-merge's single gate: `qualify` and `open` and `refresh` hand off to `automerge.py` and `refresh.py`, `decline` prints the repeat-rule line, and `run` readies and merges one PR at a pinned head. This ticket ports it to `scripts/merge.py` under the milestone's port recipe, keeping every argument, output line, and exit code, so a defect in the port could merge the wrong head or a PR on the wrong base.

## Scope

Pointers are to where to look; the design (Ported script, State machine model, Behavior rules) owns the contract and names.

1. **Model first, passing on the live `.sh`.** Add `tests/acceptance/models/merge.json` and `tests/acceptance/test_merge_model.py` (shape: `modelcheck.py`'s `ModelCase`), with `origin` the `scripts/merge.sh` at this PR's base tip. The model records `merge.sh` as it behaves, quirks included (a bug found goes to BACKLOG.md as a `[follow-up]`, never fixed here). It covers every subcommand (`qualify`, `run`, `decline`, `open`, `refresh`) and every exit code the header documents (0, 2, 3, 4, and 1 for `refresh`). States are observable worlds, for example whether `gh` was called, which gh calls ran and in what order, whether the message-prepare files were cleaned, and whether `checkpoint.json` changed. The `run` inputs split the failure points (prepare fails, base read fails, `REPO.md` has no `baseBranch`, base differs, ready fails, merge fails with and without a moved head, clean fails after success) so each is one transition. The existing `tests/acceptance/test_merge.py` and `test_automerge.py` stay as they are for cases the model repeats; add no duplicate.
2. **`scripts/merge.py`** (new, stdlib only, `#!/usr/bin/env python3`). Its module docstring is the `merge.sh` header with each `merge.sh` changed to `merge.py` (other scripts' names in it stay as they are at the base). Look at `scripts/merge.sh` for the logic and at `scripts/automerge.py` and `scripts/refresh.py` for sibling style.
   - Argument checking follows the `.sh` order and messages (usage lines and `merge.py: <reason>` on stderr, exit 2) and runs before any gh call or file write, for every subcommand, including the `pr` number and project-dir checks that run after the per-subcommand checks.
   - `qualify`, `open`, and `refresh` hand off to `automerge.py` and `refresh.py` as a subprocess (or `os.execv`) built with `plugin.script_cmd`, passing the same arguments in the same order and returning the child's exit code with its stdout and stderr unchanged.
   - `decline` imports `declines` from this scripts directory (put on `sys.path` first, as `automerge.py` does) and prints `declines.decline_lines(...)`, exit 0.
   - `run` keeps the `.sh` sequence exactly: `merge-message` `prepare` (called through `script_cmd`, stdout and stderr together; a non-zero exit declines with the first non-empty line, or a `merge-message.py prepare exited <code>` text when it printed nothing, and runs no clean); the PR base read (`gh pr view --json baseRefName`) against `REPO.md` `baseBranch` (read at `<project-dir>/../../REPO.md` with `next.frontmatter_value`, so quotes and a ` #` comment are dropped); `gh pr ready`; `gh pr merge --<method> --match-head-commit <pin>` with `--admin` only when `<admin>` is `true` and `--subject`/`--body-file` exactly when `prepare` printed both; then `merge-message` `clean`, whichever way it ended once `prepare` succeeded. Every value reaches `gh` as one list element, never through a shell string. Nothing is retried. The "first line" of an output is the first line holding any character, as the `.sh` takes it.
   - Messages that name another script use its `.py` name (owner rule, design "Script names in other scripts' output"): the `merge-message` prepare and clean texts above. Keep the `.sh`'s `issue:` line on a failed clean with exit unchanged.
3. **Messages in other scripts that name `merge.sh`** change to `scripts/merge.py` (new): the `qualify` and `open` error lines in `scripts/automerge.py`, the skip line in `scripts/refresh.py`, and the docstrings of `automerge.py`, `refresh.py`, `declines.py` (and `gate.py`, `babysit.py`, `open-pr.py` where they quote the command). No reader parses these lines at the base (searched scripts, tests, references, and commands); if the implementer finds one, it accepts both forms.
4. **Callers.** No shell script calls `merge.sh`; Python callers (`gate.py`, `babysit.py`, `open-pr.py`) go through `script_cmd` and need no edit beyond the docstring and comment mentions in item 3.
5. **Prompts and docs naming `merge.sh`** (the search over the prompt dirs, `docs/`, every other doc and source dir found it only in the prompt files below): every call line becomes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge.py" ...` (the script is new), and every prose mention names `merge.py`. At the base these are: `commands/manage.md` (the Denied-call rule's example rule and `--with-merge` flag list, the `open` call in the decline sweep, the `refresh` row, the `merge.sh run` exit reference), `references/manage/prs.md` (Auto-merge `qualify`, `run`, `decline` calls, the header pointer, the Failed merge text, the denial sentences), `references/manage/merge.md`, `commands/init.md` (`--with-merge`), and `commands/upgrade.md` (the allow-rule check list entry and its cost line). The Denied-call and allow-command text is rewritten by an earlier ticket, so edit what is left after rebasing, not the base wording. Keep each prompt within its `test_load_budget.py` cap.
6. **Tests that name the script** switch to `merge.py` (run through `Scratch.run`'s extension dispatch, or `python3` where a test calls `subprocess` directly), and keep their assertions: `test_merge.py` (`self.script` in each class), `test_automerge.py` (`qualify` helper's `["bash", ...merge.sh]`, the `decline` helper, the `open` and usage helpers, its copied-scripts case), `test_next.py` (the `merge.sh decline` runs and docstring), `test_allow.py` (the loop over script names for `--with-merge`, and the assertion that no merge rule is written without the flag), `test_checkout.py` (the `merge.sh` rule assertions in its allow tests). A test that asserts the absence of a `merge.sh` rule or name asserts the `merge.py` form too, so it can still fail. Rule for any other test found naming it: it gets the new name and keeps its expected values, except `test_python_allow_rules_migration.py` (respec 1): it tests the frozen migration's inference from old `bash merge.sh` rules, so its `merge.sh` rows keep the old name on purpose and the file is not edited.
7. **Delete `scripts/merge.sh`.** Set `tests/acceptance/models/merge.json` (new) `origin.commit` to this PR's base.

**Out of scope:** `migrations/*.sh` and `migrations/*.md` (frozen); `tests/acceptance/test_python_allow_rules_migration.py` and its `merge.sh` rows (respec 1, they pin the frozen migration's old-name input); the `allow` table (an earlier ticket emits both forms); changing what `merge-message`, `stale-body`, `ci-wait`, `checks-evidence`, or `graph` do or which name their own mentions in `merge.py`'s docstring carry (their ports edit it); any fix to a quirk the model exposes.

## Diagrams

`run` is an ordered sequence a result depends on, so its path is shown in read, act, record phases (every box is a call, every edge a rule from Scope item 2).

```mermaid
flowchart TD
  subgraph read
    A[args valid, project dir exists] --> B[merge-message prepare]
    B -->|exit non-zero| X1[declined merge-failed, exit 3, no clean]
    B -->|ok: subject, body-file| C[gh pr view baseRefName]
    C --> D[REPO.md baseBranch]
  end
  C -->|read failed| E
  D -->|missing or not equal to base| E[declined merge-failed]
  subgraph act
    D -->|equal| F[gh pr ready]
    F -->|fails| E
    F -->|ok| G["gh pr merge --match-head-commit pin"]
    G -->|fails: one diagnostic head read| E
  end
  subgraph record
    G -->|ok| H[print merged at pin]
    H --> I[merge-message clean]
    E --> I2[merge-message clean, exit 3]
  end
```

## Acceptance criteria

- [ ] `tests/acceptance/test_merge_model.py` passes for the live `merge.py` and for the old `merge.sh` taken from `origin.commit`, `models/merge.json` loads and is total, and every exit code the header documents is used by some transition
- [ ] Every argument error (wrong count, a bad method, pin, admin, class, head, or repo, a non-numeric or zero `pr`, a trailer or detail with a line break, a missing project dir, a bad refresh variable) exits 2 with a usage or reason line on stderr that names `merge.py`, makes no `gh` call, and writes no file (a test with a logging `gh` stub and a project tree compared before and after)
- [ ] `run` order: `gh pr ready` is called before `gh pr merge`, and `gh pr merge` is not called when ready fails, when the PR base read fails, when `REPO.md` has no `baseBranch`, or when the PR base differs from it; the break to catch is a `merge` call after any of them
- [ ] `run` passes the pin as `--match-head-commit`, adds `--admin` only for `true`, and adds `--subject` and `--body-file` only when `prepare` printed both; a trailer or subject holding spaces, quotes, or `$(...)` reaches `gh` as one unchanged argument (a test reads the stub's logged arguments; the break to catch is passing any value through a shell string)
- [ ] `run` calls `merge-message clean` once after `prepare` succeeded, after a merged PR and after each decline (base failure, ready failure, merge failure), and not when `prepare` failed; a failed clean adds an `issue:` line and leaves the exit code unchanged
- [ ] A failed `gh pr merge` declines with the first stderr line, appends `; head moved from <pin> to <head>` only when a diagnostic `gh pr view` reads a head that does not start with the pin, and makes exactly one merge call (no retry)
- [ ] `qualify`, `open`, and `refresh` return the exit code and unchanged stdout and stderr of `automerge.py` or `refresh.py` for each exit they have (0, 3, 4 for `qualify`; 0 for `open`; 0, 1 for `refresh`), and `merge.py` runs without its exec bit set
- [ ] `decline` prints the same lines as the old script for each class and for a detail that fakes a carried head (dropped, with the `issue:` line), and exits 0
- [ ] The `qualify`/`open` error lines of `automerge.py` and the skip line of `refresh.py` name `merge.py`, and `prepare`/`clean` failure texts in `run` name `merge-message.py` (a test reads each stderr or stdout line)
- [ ] `scripts/merge.sh` no longer exists and `scripts/merge.py` does; `allow --with-merge` writes a rule for `merge.py` and none for `merge.sh` (`test_allow.py`, `test_checkout.py`), and the `--without` assertions still fail if any merge rule is written
- [ ] After a rebase onto the base, no prompt file under `commands/`, `references/`, `agents/`, or `pipelines/`, and no doc under `docs/`, names `merge.sh`, and each call line of the script uses `python3` and the `${CLAUDE_PLUGIN_ROOT}` path
- [ ] The existing tests of `merge`, `automerge`, `next`'s decline parity, and the allow tests keep their expected values, differing only in the script name; `test_load_budget.py`, `test_allow_coverage.py`, and `commands.lint` pass
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: item 6's catch-all rename would have rewritten `test_python_allow_rules_migration.py`, whose `merge.sh` rows test frozen migration 020.
- Changed: item 6 and Out of scope exclude that file (searched `tests/` and `migrations/` at the base: no other unlisted test names `merge.sh`).
- No branch work exists; nothing else changes.
