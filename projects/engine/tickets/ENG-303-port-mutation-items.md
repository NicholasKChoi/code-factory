# ENG-303: Port mutation-items to Python

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (the prompt call lines change in `agents/` and `commands/`); Plugin paths stay portable (the changed calls keep `${CLAUDE_PLUGIN_ROOT}`); Merging stays gated (Paths include `scripts/**`; the script only reads a work tree and report files and opens or merges no PR)
- **Unverified assumptions**: `git diff -U0 --no-color --no-ext-diff --no-renames`, `git ls-files -z --others --exclude-standard`, `git merge-base`, and `git rev-parse --verify --quiet --end-of-options` give the same output and exit codes when the port runs them as subprocesses as when `python3 -I` ran the same argv from the `.sh` heredoc (tests run real git against scratch repos; no fake)
- **LOC estimate**: 390 (`scripts/mutation-items.py` about 390: about 310 lines are the two Python heredocs of the `.sh` moved as the module body, about 80 are new, the shell around them in Python: argument checks, the `top`/`sha`/merge-base steps, the `check` dispatch, exit mapping; models, tests, and prompt edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-271, ENG-288
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; the milestone design's "Ported script" contract and Behavior rules (port ordering, name in messages); `plans/M7.md` row AM

## Context

M7 ports every `scripts/*.sh` to a stdlib-only `.py` that a total state-machine model proves equivalent. `scripts/mutation-items.sh` lists the test items a work tree adds or changes against a base and, in `check` mode, compares them with the implementer reports' `## Mutation checks` tables; implementer, review, and the manager's mutation-record check call it. It is mostly two Python heredocs (the listing and the `check` comparison) inside a small shell wrapper, so the port moves the heredocs into the module and rewrites only the wrapper, keeping every exit code, output line, and quirk.

ENG-271 (agents/implementer.md) and ENG-288 (agents/review.md) edit the same prompt files in other sections; they are listed in Depends on so the edits do not collide.

## Scope

The port recipe and names come from the milestone design (Behavior rules, "port of `<name>`"; Ported script). Do the steps in this order, in one PR.

1. **Model.** Add `tests/acceptance/models/mutation-items.json` and `tests/acceptance/test_mutation_items_model.py` (`ModelCase`, from ENG-264), passing on the live `scripts/mutation-items.sh` before the `.py` exists. `origin.path` is `scripts/mutation-items.sh`; `origin.commit` is this PR's base tip. `kind` is `one-shot`. State ids, input ids, and how the argument space is split are the implementer's; the world is a scratch git work tree plus report files. `exits` is `[0, 1, 2]`. The cases the model must cover, from the header and the existing tests:
   - listing mode: a diff that adds no test item prints only the `at <sha> <hash>` line (exit 0); a tracked test edit, an untracked test file, and a staged-only change each print items with `file:line kind text` lines in diff order then untracked files; a non-test file never changes the hash; an unrecognized file under a `tests/` directory is named on stderr as skipped with exit 0; a moved or re-indented line is not an item;
   - listing failures, each exit 1 with nothing on stdout: a directory that is not a git work tree, a `<base>` that does not resolve, and a `<base>` with no merge-base with HEAD;
   - usage, exit 2: wrong argument count, an empty argument, and a two-argument call whose first argument is `check` (a listing of a checkout named `check`, not the check mode);
   - `check` mode: clean (exit 0, no output, also when the listing has no item and no report is read); a listing item with no row, with a row whose last cell is empty or `none` or `gap`, and a stale hash each print a problem line (exit 1); `--skip-hash` and `--skip-item` each remove the problem they name; a report missing its section or its `at` line prints a problem; an unreadable report exits 1; `check` with a report name not ending `-<n>.md`, an empty argument, or a `--skip-item` with no value exits 2 with the check usage line.
2. **Port.** Add `scripts/mutation-items.py`, starting `#!/usr/bin/env python3`, run as `python3 <path>`, stdlib only. The module docstring is the old header with each `mutation-items.sh` changed to `mutation-items.py`. Arguments, stdout and stderr lines, exit codes, and environment are unchanged. The two heredoc bodies become the module body; the `check` dispatch calls the listing as a function rather than re-running the script as a subprocess, with the same output and exit mapping (a listing failure exits 1 with the listing's stderr and nothing on stdout). Each `git` call is a subprocess with the argv the `.sh` and its heredoc use, and any failed `git` command decides the exit (fail closed). The heredocs ran under `python3 -I`, which the shebang cannot pass: the port must not import anything that a module beside it in `scripts/` could shadow, and must not depend on the current directory being on `sys.path`.
3. **Switch every caller, same PR.**
   - Prompt call lines and mentions, each changed to `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py" ...` keeping the Plugin script calls shape: `agents/implementer.md` (the listing call, the `mutation-items.sh run` quote in the Mutation checks bullet, and the `check` call), `agents/review.md` (the `check` call), `commands/manage.md` (the Mutation record check call). Rule: every `mutation-items.sh` mention in `agents/`, `commands/`, `pipelines/`, and `references/` at this ticket's base becomes `.py`; `references/` and `pipelines/` hold none today, so this covers whatever ENG-271 or ENG-288 leave.
   - `commands/upgrade.md`'s allow-rule check list: a line naming `mutation-items` changes to the `.py` name if the list holds one at the base (none does today; this is a rule for whatever ENG-268 adds).
   - Shell callers: none (searched the scripts, the bot, the hooks, and the migrations; the only shell mention outside the script is the allow table row, which the allow port owns). Python callers: none.
   - Tests: `tests/acceptance/test_mutation_items.py`, `test_mutation_items_check.py`, and `test_mutation_items_stamp.py` (each `SCRIPT` constant) run the `.py`; any assertion in them or elsewhere that names `mutation-items.sh` as text changes to the `.py` name, and a test that names neither keeps its assertions (the implementer lists each test it edits).
   - Messages: the script's own usage and error lines (`usage: mutation-items.sh ...`, `mutation-items.sh: <path> is not a git work tree`, `... does not resolve`, `... cannot read ...`, `... git <cmd> failed`, `... skipped <path>: ...`) name the new `.py`. Searched the scripts, the bot, the hook, the docs, the README, the templates, and the tests for a line of another script that names `mutation-items.sh`, and for a parser of a `mutation-items.sh:` line: none found, so no parser needs both forms. Review and the implementer read only the `at <sha> <hash>` line and the item lines, which carry no script name.
   - Docs and README: no statement names the script; nothing to edit. The listing's `.sh` kind map for test files (`.sh`/`.bats` under `tests/`) is data about target repos, not a call to this script, and stays.
4. **Delete** `scripts/mutation-items.sh`. The frozen migrations stay as they are. The allow table and `test_allow*.py` are not edited (the table already emits both forms). Set the model's `origin.commit` to the PR base.

**Out of scope:** changing the listing or `check` rules; fixing any quirk the model exposes (a bug found goes to BACKLOG.md as a follow-up, and the port keeps it); the `allow` table; the other `.sh` scripts; `ENG-271`'s and `ENG-288`'s own edits.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The model loads without `ModelError`, passes against the live `.sh` at the commit before the `.py` and the deletion, and passes for both impls (`py` from the `.py`, `sh` from the archive at `origin.commit`) once the `.sh` is gone; `origin.commit` is this PR's base tip
- [ ] The model covers every case listed in Scope item 1, and each `exits` code (0, 1, 2) appears in a transition
- [ ] `mutation-items.py` prints the same `at <sha> <hash>` line (the hash included) and the same item lines as the archived `.sh` for the same work tree in each of: a tracked test edit, a staged-only edit, an untracked test file, a deleted test file, a moved line, and a non-test change; a test fails if the hash differs between impls
- [ ] `mutation-items.py check` prints exactly the problem lines the archived `.sh` prints and exits with the same code for: a listing item with no row, a row whose last cell is `none`, a stale hash, a missing section, a missing `at` line, and a report that cannot be read; `--skip-hash` and `--skip-item` each remove only the problem they name; the newest report (highest `-<n>`, compared numerically so `-10` is newer than `-9`) decides the hash comparison
- [ ] `check` does not start a second copy of the script: a test that makes the listing fail (not a git work tree) sees exit 1, empty stdout, and the listing's stderr line naming `mutation-items.py`
- [ ] Exit 1 with nothing on stdout for a non-git directory, an unresolvable base, and a base with no merge-base; exit 2 for wrong argument count and for any empty argument; the usage line, the listing-failure lines, and the check usage line name `mutation-items.py`, not `.sh`
- [ ] A failed `git` command inside the listing exits 1 and prints no item lines (a test fails if the failure is treated as an empty diff)
- [ ] A test file named like a stdlib module in the work tree or in the cwd does not change the output (the `-I` isolation of the heredocs is kept)
- [ ] With `mutation-items.sh` deleted, `test_mutation_items.py`, `test_mutation_items_check.py`, and `test_mutation_items_stamp.py` pass against the `.py` with their assertions on listing and `check` behavior unchanged; the implementer lists every test edited
- [ ] After the change, `agents/implementer.md`, `agents/review.md`, and `commands/manage.md` name no `mutation-items.sh`, and each call line runs `mutation-items.py` through `python3` (review-checked prompt text; `test_allow_coverage.py` also fails if a call has no allow rule)
- [ ] The full acceptance suite (`scripts/test-parallel.sh`), `test_allow_coverage.py`, and `test_load_budget.py` pass; `python3 -m py_compile scripts/mutation-items.py` passes
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-23 (review)
Source: reports/ENG-303-review-4.md; passed tips: none; bounced tip: 69c515745e6948cad7e0835310b257448925b835

### Required fixes
- [ ] tests/acceptance/test_mutation_items_model.py:7 - (text) Replace "A report's hash and items come from the impl's own listing of the state, which is what a recorded run would quote." with exactly: "A report's hash comes from the live script's listing of the state (the `.py` once it exists), as a recorded run would quote it, whichever impl runs the input, so a `check` transition run on the archived `.sh` also fails when the two impls hash a state differently; its item row names `a.test.ts:1`, the one item of every state that lists one."
- [ ] agents/implementer.md:76 - (text) Replace `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py` with exactly `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py"`; change nothing else on the line.
- [ ] agents/implementer.md:164 - (text) Replace `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py` with exactly `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py"`; change nothing else on the line.
- [ ] agents/review.md:105 - (text) Replace `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py` with exactly `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py"`; change nothing else on the line.
- [ ] reports/ENG-303-implementer-<next>.md Mutation checks - Rebuild the record at the new tip, since fix 1 changes the hash. Key the problem claim rows as `claim tests/acceptance/test_mutation_items_port.py:72 <problem>` (not `:85`/`:92`). Add `claim tests/acceptance/test_mutation_items_port.py:101 a stdlib-named module beside the script is not imported` (break `del sys.path[0]` to `pass`, failing `:109`) and `claim tests/acceptance/test_mutation_items_port.py:112 a failed git command is not an empty diff` (break `if code:` to `if False:` in `git()`, failing `:121`), with line numbers updated if fix 1 shifts them.
