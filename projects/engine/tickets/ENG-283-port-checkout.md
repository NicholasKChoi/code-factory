# ENG-283: Port checkout.sh to checkout.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (Paths include scripts/**; the script and its model run no `gh pr`, and the fake `gh` fails a test that calls it); Rules agree across agents (the prompt call lines and the sentences naming the script change in every file that states them); Plugin paths stay portable (prompt call lines keep `${CLAUDE_PLUGIN_ROOT}`); State upgrades are never skipped (Paths include `templates/**`; the ticket edits no template field or state format, only a comment if the search finds one that names the script)
- **Unverified assumptions**: `os.rename` of a directory onto an existing empty directory replaces it without error on Linux, while the base's `mv -nT` refuses to, so the lost-race check on the target path is made explicitly before and after the move; a `git` found by name on `PATH` is what every call runs (the acceptance tests put wrapper `git` and `gh` scripts first on `PATH`, so a call by absolute path would bypass them); the end state of the callees after their ports (ENG-269 `code-repo`, ENG-273 `graph`) is that each is run as `python3 <name>.py` by shell callers and resolved by `plugin.script_cmd` for Python callers
- **LOC estimate**: 800 (`scripts/checkout.py` about 780: argument and context loading, the checkout kind judge, the six subcommands, the bounded origin fetch with its HTTPS retry, the replay guard and reconcile logic, clean's row reader and walk, convert's legacy classifier; call-line and message edits in `scripts/rebase.sh` and the Python callers about 20; prompts, tests, and docstring excluded). It stays one ticket: it is one state machine over one on-disk contract (what is a task, scratch, legacy, or untagged checkout), and a split would put `clean` and `scratch`, which share `kind_of`, `read_rows`, and `remove_path`, in different PRs
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-269, ENG-273, ENG-282
- **On merge**: none
- **Source**: `design/M7.md` Behavior rules "port of `<name>`", "port" rows, "Script names in other scripts' output", criteria M7.1, M7.2, M7.6; `plans/M7.md` row S2, the port recipe, and Q1 (owner answer in the design)

## Context

`scripts/checkout.sh` is the factory's only code that creates and bulk-removes checkouts, and M7 replaces every `.sh` with a `.py` that the same model proves equivalent. A defect in `read_rows`, `judge_checkout`, or `clear_scratch_path` (REPO.md `criticalPaths`) deletes a live task checkout or another project's work, so every destructive step keeps failing closed. The model and its test (ENG-282) already pass on the live `.sh`; this ticket resets the model's `origin.commit` to its own base, adds the `.py`, switches every caller, and deletes the `.sh`, as the port recipe orders.

## Scope

Pointers are to where to look; names come from the milestone design and from ENG-264 (checker), ENG-265 (`plugin.script_cmd`), ENG-282 (model), ENG-269 and ENG-273 (callees) in their end state.

1. **Model.** `tests/acceptance/models/checkout.json` (added by ENG-282): set `origin.commit` to this PR's base tip (the `origin/main` tip when the work starts, advanced when the branch is rebased; a reviewer checks it) and keep `origin.path` `scripts/checkout.sh`. `tests/acceptance/test_checkout_model.py` (added by ENG-282) is unchanged except where the `.py` makes a builder or predicate need it. The model passes on both impls with the `.sh` gone (the `sh` impl runs the archived copy).
2. **`scripts/checkout.py`** (a new file, stdlib only, `#!/usr/bin/env python3`, run as `python3 <path>`). The module docstring is the old header with each `checkout.sh` changed to `checkout.py`, edited only where the text below changes: the exit-5 and `convert` rerun text now says `python3 '<self>' convert '<factory>'`, and the stderr prefix is `checkout.py: `. Arguments, stdout lines, exit codes, environment variables (`CODE_FACTORY_FETCH_TIMEOUT`, `CODE_FACTORY_MOUNTINFO`), the `<root>` and slug rules, the checkout tags (`code-factory.checkout`, `code-factory.project`), and every file read and written are unchanged. Every quirk of the `.sh` is kept (design: a port never fixes behavior; a bug found goes to BACKLOG.md as a `[follow-up <id>]` item named in the report). Rules for the port:
   - **Failure shape.** Every git or filesystem failure that the `.sh` turned into exit 1 through its ERR trap still ends with exit 1 and a line `checkout.py: failed: <the command>`, printed once. Git's own stderr is printed with the `checkout.py: ` prefix, and every stderr line the script prints carries the prefix. Git and `timeout`-style helpers are run by name through `PATH`, so a wrapper `git` earlier on `PATH` is used.
   - **Callees.** Calls to `code-repo` and `graph` go through `plugin.script_cmd` (the `plugin` module is imported from this file's own directory), so a callee present as `.py`, as `.sh`, or in either form resolves per call. A `graph` call that cannot start or exits non-zero is the unreadable-graph case below. The rerun text uses `os.path.realpath` of this file, as the base did.
   - **Fetch.** The bounded origin fetch (`CODE_FACTORY_FETCH_TIMEOUT`, hard kill 5 seconds later, `GIT_TERMINAL_PROMPT=0`), the one HTTPS retry for the scp-style and `ssh://git@` forms with `gh auth git-credential`, and the fall back to the code repo's last-fetched origin refs keep their statuses (124, 137, 128) and their warnings.
   - **Destructive steps fail closed** (`read_rows`, `judge_checkout`, `clear_scratch_path`, `remove_path`): a value that decides a removal is never defaulted on error. `read_rows` reads every project's task graph and archive before any removal and exits 1 with nothing removed when any one cannot be read; `clear_scratch_path` judges the path by its kind before any change and removes only this project's scratch checkout or a plain dir holding no checkout; a removal that does not leave the path gone is a failure, not a success.
   - **Temp dirs and the target path.** A create works in a `.tmp-<slug>@<name>-` dir under `<root>` and removes it on every exit, including an exit through an error and a signal that Python can handle; the move into place refuses a path that appeared meanwhile (`lost a race`, exit 1) and leaves no new empty parent behind. Names, `.tmp-*` skipping during the walk, and the parent cleanup up to `<root>` are as before.
3. **Callers**, per the port recipe:
   - Delete `scripts/checkout.sh`.
   - Prompt call lines and sentences that name `checkout.sh` in `commands/`, `agents/`, `pipelines/`, and `references/` (every file the search finds, for example `references/common.md`, `commands/manage.md`, and each `agents/*.md` that names the script): the call lines become `python3` calls of the new `checkout.py` under `${CLAUDE_PLUGIN_ROOT}/scripts/` and keep the Plugin script calls shape; the prose names the new file. The prompts stay under their `test_load_budget.py` caps.
   - `scripts/rebase.sh` (a not-yet-ported shell caller): each call line becomes a `python3` call of the new `$here/checkout.py`, and each message it prints that names the script (the `scratch` failure stop reasons and the `cleanup:` line for a failed remove) names the `.py`.
   - Python callers go through `script_cmd` already; the messages they print that name the script (`gate.py`, `rebases.py`, `run-pass.py`, `batch.py`, in text and docstrings) name the `.py`. Per the owner answer, every parser of such a line accepts both the `.sh` and the `.py` form. The search for parsers of these lines (`gate`, `run-pass`, `rebases`, `drive-end`, `babysit`, the prompts) is the implementer's step 0: the grep at the base finds none, and the report records the search and its result.
   - Comments naming the script in other scripts (for example the header of `scripts/code-repo.sh`, which ENG-269 may already have ported, `scripts/pull-main.sh`, `scripts/push.sh`), any comment in `scripts/allow.sh` or its ported file, and the tests named below.
   - Tests that run or name the script change to the new file, keeping their assertions except where the text itself changed: `tests/acceptance/test_checkout.py` (its `SCRIPT`, the stderr prefix assertions, the exit-5 rerun text, the `failed:` line prefix, the header-documentation test, which reads the module docstring, and the allow-rule test, which expects the `python3` rule of `checkout.py`), `test_task_clones_migration.py` (its `SCRIPT`, the stderr prefix, and the allow rule it expects), `test_run_pass.py` (the runs of the script, the plugin copy that wraps it with a stub, and the two expected failure texts), `test_gate.py`, `test_allow.py` (the list of names whose rules a with-prs and with-merge run adds: `checkout` takes the `python3` form), and every other test the search finds that runs `scripts/checkout.sh` or asserts its name in a message. Prose-only mentions of the name in a test string, such as `test_fetch_wording.py`'s sample text, stay. The implementer lists every test it edits.
   - No doc under `docs/`, `README.md`, or `templates/` names `checkout.sh` (searched at the base); the implementer repeats the search at its base. Frozen: `migrations/*.sh` and `migrations/*.md` (005 reaches the script through the resolver ENG-267 added).
4. **Tests added** (in `test_checkout.py` unless the model test is the better home): the cases of the acceptance criteria below that the model and the existing cases do not already pin.

**Out of scope:** `scripts/rebase.sh`'s other lines (its own port is a later ticket), changing `checkout`'s allow-rule shape (the table already emits both forms), `migrations/*`, any behavior change (a quirk the model exposes stays and goes to BACKLOG.md), the `plugin` and `modelcheck` modules, and `drive-loop.sh`.

## Diagrams

```mermaid
flowchart LR
  CALLERS["prompts, gate.py, rebases.py, run-pass.py, rebase.sh"] -->|"task|scratch|fetch|remove|clean|convert args"| CO["scripts/checkout.py"]
  CO -->|"script_cmd('code-repo'): code repo path"| CR["code-repo"]
  CO -->|"script_cmd('graph') list branch status: rows"| GR["graph"]
  CO -->|"clone, fetch, reset, rebase"| CK["checkouts under FACTORY_DIR/worktreeRoot"]
  CO -->|"fetch -q --prune, bounded; HTTPS retry"| ORIGIN["origin"]
  GR -->|"TASK-GRAPH.md and ARCHIVE.md of every project"| CO
```

The `clean` path, grouped as read, act, record:

```mermaid
stateDiagram-v2
  [*] --> Read: clean
  Read --> Failed: any graph or archive unreadable
  Failed --> [*]: exit 1, nothing removed
  Read --> Judge: all rows read (live, retired)
  Judge --> Kept: legacy, untagged, debug, live row, no row, other project scratch
  Judge --> Removed: own scratch, or only retired or archived rows
  Removed --> Kept: remove failed, line printed, exit 0
  Kept --> [*]: print kept line (other project scratch prints nothing)
  Removed --> [*]: print removed line
```

## Acceptance criteria

- [ ] The model passes on both impls for every transition, with `scripts/checkout.sh` absent so the `sh` impl runs the archived copy at `origin.commit` (a test fails when `scripts/checkout.sh` exists, since the live copy would be run in place of the archived one), and `origin.commit` is the PR's base tip (review checks it). `load_model` accepts the file, and every exit in `exits` is used.
- [ ] `read_rows` fails closed: with one project's graph or archive unreadable (the `graph` callee exits non-zero, or the file is unreadable), `clean` exits 1, prints no `removed` line, and every checkout, including one that is only on retired rows, is still on disk. The unreadable file is another project's, not only this one's. A test fails if the failure is treated as no rows. (`test_checkout.py`)
- [ ] `read_rows` merges rows across projects: a branch that is live in one project's graph and `integrated` or archived in another's is kept as `live row`; a branch only on archived rows or on integrated, superseded, or discarded rows is removed; a row with an empty branch or fewer than three fields adds nothing. A test fails if the last row read wins over a live one. (`test_checkout.py` or the model test)
- [ ] `judge_checkout` decides by kind and then by row, and the cases hold on the `.py`: a legacy worktree, an untagged clone (also a clone whose `.git` is a symlink), and a task checkout under `debug/` are kept with their reasons even when its branch is retired; another project's scratch checkout is left with no output line, and this project's scratch checkout is removed; a task checkout on a live row is kept, on no row is kept as `no graph row`, and only on retired rows is removed. A test fails if any kept checkout is removed or the removable one is kept. (`test_checkout_model.py`, `test_checkout.py`)
- [ ] `clear_scratch_path` refuses before it changes anything: `scratch` at a task checkout, an untagged clone, another project's scratch, a plain dir that holds a checkout, a file, or a symlink exits 2 with the path and leaves the target and everything under it as it was; a legacy worktree exits 5; this project's scratch and a plain dir holding no checkout are replaced by a fresh clone; a path that cannot be removed exits 1 with `could not remove`. A test fails if a refused target loses a file. (`test_checkout.py`)
- [ ] `remove` of a task, a scratch, and a plain dir holding no checkout deletes it and the parents left empty, up to but not including `<root>`; an untagged clone, a path inside another checkout, and a plain dir holding a checkout exit 2 with the target intact; an absent target prints `absent`. When a removal fails, `clean` prints `kept <path> (remove failed)`, exits 0, and still judges the remaining checkouts. (`test_checkout.py`)
- [ ] The exit-5 and `convert` rerun text names `python3 '<path of checkout.py>' convert '<factory>'` with the path realpath-resolved, and no stderr or stdout line names `bash` or `checkout.sh`. Every stderr line is prefixed `checkout.py: `, a failing git call prints git's own lines prefixed and exactly one `checkout.py: failed:` line naming the call, and a wrapper `git` earlier on `PATH` is the one that runs. (`test_checkout.py`)
- [ ] `task` keeps its work-preserving rules on the `.py`: a dirty tree, an untracked file in the way, local-only commits the replay guard stops, and a rebase that conflicts or fails exit 4 with the branch, `HEAD`, and tree unchanged; a fast-forward, a reset to origin when no commit exists since the checkout's last fetch, and a rebase that drops patch-identical commits succeed; `<base>` equal to `<branch>` exits 2; a missing `<base>` exits 3. Every created or reused path leaves no `.tmp-*` dir behind, and a race to the path exits 1 without replacing what appeared there, also when the thing that appeared is an empty directory. (`test_checkout.py`, `test_checkout_model.py`)
- [ ] The origin fetch is bounded and retried as before: a fetch that exceeds `CODE_FACTORY_FETCH_TIMEOUT` is killed, an SSH-form origin URL gets one HTTPS retry and a failed retry falls back to the code repo's last-fetched refs with a warning on stderr, a non-SSH URL is not retried, and a bad `CODE_FACTORY_FETCH_TIMEOUT` exits 2 before any fetch or clone. (`test_checkout.py`)
- [ ] `code-repo` and `graph` are resolved per call: in a fake plugin copy where a callee exists only as a stub `.py`, only as a stub `.sh`, or in both forms, `checkout.py` runs the one `script_cmd` picks (`.py` when both) with the same arguments, and a callee that is missing or exits non-zero ends the command with exit 1 and no removal. (`test_checkout.py`)
- [ ] `convert` keeps its judge order on the `.py`: a detached legacy worktree is deleted, one whose HEAD branch is not its path is skipped, an in-progress operation is skipped, another repo's worktree is skipped, a clean one is converted in place keeping commits and uncommitted files, and a mount point (through `CODE_FACTORY_MOUNTINFO`) exits 3 with a `normal-shell:` line before any change. (`test_checkout_model.py`, `test_checkout.py`)
- [ ] A transition that calls `gh` or changes origin's refs fails its test, as before. No existing assertion is removed or weakened: every edited test keeps its assertions except the script path, the stderr prefix, the rerun text, the allow-rule form, the failure texts that name the script, and the header-documentation assertions, and the implementer lists every test it edits. (`test_checkout.py`)
- [ ] The messages other scripts print about a failed `checkout` call name the `.py`: a test of each caller's failure path (`rebase.sh` when the `scratch` call fails, `gate.py`, `rebases.py`, and `run-pass.py` when `task` or `clean` exits non-zero) sees the `.py` name and not the `.sh` name. A parser of any such line accepts the `.sh` and the `.py` form: a test feeds each parser the Scope search finds a line of each form and gets the same result; when the search finds none, the report says so. (`test_run_pass.py`, `test_gate.py`, `test_rebase.py`, `test_rebases.py`)
- [ ] No prompt file under `commands/`, `agents/`, `pipelines/`, or `references/` names `checkout.sh`, and the sentences there that state the script's exit meanings and rules match what the `.py` does. `test_load_budget.py`, `test_allow_coverage.py`, and `commands.lint` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
