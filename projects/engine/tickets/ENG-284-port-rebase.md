# ENG-284: Port rebase.sh to rebase.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (Paths include scripts/**, agents/**; `rebase` force-pushes open PR branches but opens, un-drafts, and merges nothing); Rules agree across agents (the call lines and statements it edits in agents/, commands/, references/); Plugin paths stay portable (prompt call lines keep `${CLAUDE_PLUGIN_ROOT}`); State upgrades are never skipped (Scope searches `templates/` and edits no state format, REPO.md field, or state dir layout, so no migration); No owner answer is lost (Scope searches `bot/` and edits no bot code)
- **Unverified assumptions**: `git rebase --onto <new> <old>` on a detached HEAD, run with `rebase.autoSquash`, `rebase.autoStash`, and `rebase.updateRefs` forced off, stops with unmerged paths and a `rebase-merge` or `rebase-apply` git dir on a conflict, and drops a commit patch-identical to one on the new parent; `git merge-base --is-ancestor` exits 0, 1, or another code for a broken repo; a `push --force-with-lease=<child>:<sha>` is rejected when origin moved the branch; `gh pr list --json number,headRefName,baseRefName,mergeStateStatus` returns the fields the stack check reads (all faked by the acceptance tests' `gh` stub, and real git is used for the rest)
- **LOC estimate**: 420 (`scripts/rebase.py`: usage and argument checks about 90, stack check and fork-form refusals about 110, replay, verify, and push loop about 120, head record and the `action:` line and cleanup and signal handling about 100; the two embedded Python blocks of `rebase.sh` become module functions; model test and caller edits excluded; one unit: a single replay-and-push state machine whose cleanup and `action:` line span every path, which a split would tear)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-273, ENG-281, ENG-283
- **On merge**: none
- **Source**: `design/M7.md` Behavior rules "port of `<name>`" and "port, a caller is a not-yet-ported `.sh`", Contracts "Ported script" and "Script names in other scripts' output", criteria M7.1, M7.2, M7.6; `plans/M7.md` row T and Design question Q1

## Context

M7 ports every `scripts/*.sh` to Python behind a total state-machine model. `scripts/rebase.sh` replays, verifies, and force-pushes the open PR branches of a stack (and one PR behind its base) and is the only script that force-pushes on its own, so its port must keep every exit code, every ordering step (stack check before any push, verify before each push, lease on each push), and its cleanup on every exit including a signal.

## Scope

The design owns the model format, the port contract, and `script_cmd`; this ticket applies the port recipe to `rebase`. By the time it starts, the ports of `graph`, `push`, and `checkout` have merged: the base `rebase.sh` already calls them as `python3 "$here/graph.py"`, `push.py`, and `checkout.py` (new files from those ports, not yet at origin/main). Read `rebase.sh` at the PR base, not at today's `origin/main`, for those call lines and for message text that names them.

Order inside the one PR (design Behavior rules): model and its test passing on the live `.sh`; the `.py`; callers; delete the `.sh`.

1. **Model.** `tests/acceptance/models/rebase.json` and `tests/acceptance/test_rebase_model.py` (a `ModelCase` subclass), added first and passing on the live `rebase.sh` before the `.py` exists. `kind` is `stateful`; `origin` is `scripts/rebase.sh` with `commit` set to the PR base tip. The model must be total (modelcheck's rule) and must give a transition for each of:
   - every documented exit: 0, 1, 2, 3, 4, each reached by at least one transition;
   - the usage failures of the header (a bad `--caller` value, `--caller behind` without the fork form, the fork form with another `--caller`, `fork` without `--expect`, a bad branch name, a bad old tip, a repeated child, a missing project dir), in `stderr` as `{script}: ...`;
   - the stack-check mismatches that exit 4 without any push (child not the head of exactly one open PR, PR base not the child below, an unlisted PR based on a child, an old tip that is not an ancestor, an old tip equal to the new parent tip, an old tip that is not the fork point), and the fork-form refusals (merge state neither DIRTY nor BEHIND, not exactly one `in_review` graph row, origin tip not the `--expect` tip), which for `--caller behind` give `action: needs-you`;
   - a clean replay (exit 0) with and without `--merged`, a patch-identical commit dropped by git, a conflict (exit 3, rebase aborted), a replay or verify or push failure (exit 1, children below already pushed), and a push rejected by the lease;
   - each `--caller` value's `action:` line for each exit code (the header's table), and the `headSha` write into `checkpoint.json` after a `pushed` line, with its stderr-only skip cases (no graph row, a `pr` cell that is not a PR number);
   - the `cleanup:` line when the scratch cannot be removed (stdout ends with the `action:` line after it), and the run ending on SIGTERM (stdout is the one `action: needs-you` line when `--caller` was given; no ref moved).
   State and input ids are the implementer's. Pin the rows that hold a git sha or a scratch path by regex, not by value.
2. **`scripts/rebase.py`** (new file, stdlib only, `#!/usr/bin/env python3`, run as `python3 <path>`). The module docstring is the base header with each `rebase.sh` changed to `rebase.py` and nothing else. Behavior, arguments, stdout and stderr lines, exit codes, and ordering are unchanged. Specifically:
   - Calls other scripts only as subprocesses through `plugin.script_cmd` (`checkout` scratch and remove, `graph` list, `push`), never by import. The two heredocs of `rebase.sh` (the head record, which uses `state` and `mdtable`, and the verify step) and the stack-check heredoc become functions in the module; `state`/`mdtable` come in by import as today (`scripts/` is on `sys.path` as the script's own directory).
   - Any message that named `rebase.sh` names `rebase.py` (usage text, the usage prefix, `rebase.py: head of <child> not recorded: ...`). Per the owner answer on messages that name another script, the `stop` causes that name a callee (`checkout.sh scratch: ...`, `graph.sh list: ...`, `push.sh exited non-zero`, `checkout.sh remove ... failed`) name the callee's `.py` form, whatever the base `rebase.sh` printed. `rebases.py` already matches both `rebase.sh: head of <branch> not recorded` and the `.py` form (the resolver ticket); no parser of a line this script prints needs a new form. Re-grep `scripts/` and `bot/` for a reader of these callee names in `rebase`'s output and accept both forms in any found.
   - Order of operations kept exactly: argument and REPO.md checks before any checkout or `gh` call; scratch checkout before `gh pr list`; the whole stack check (including the fork form's graph check) before the first push; per child replay, then verify, then push with `--force-with-lease=<child>:<origin/<child> from step 1>`; `pushed` line right after each push; head record after the `pushed` line; scratch removal, then the `action:` line last.
   - Exit paths: every exit after the scratch exists aborts a stopped rebase and removes the scratch; SIGINT and SIGTERM end the run with exit 1 through that same cleanup and, with `--caller`, the `action:` line. A failure of an unexpected kind (an exception) exits 1 through the same cleanup, never with a traceback and no cleanup. Each git call that can be wrong in a way that changes a decision (`merge-base --is-ancestor`, `rev-list --count`, `rev-parse`) treats an unexpected status as failure, never as "no" (the `ancestor` rule in `rebase.sh`).
   - Keeps every `.sh` quirk (design: a port never fixes behavior). A bug the model exposes goes to BACKLOG.md as a follow-up, not into this PR.
3. **Callers** (design: a prompt call line, other docs, comments). Python callers go through `script_cmd` and need no call-line edit. There is no shell caller of `rebase.sh`. Sites found by searching `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `templates/`, `README.md`, `scripts/`, `bot/`, `hooks/`, `tests/`, and `.github/` for `rebase.sh` (migrations excluded, frozen); each changes to the `.py` name, and a prompt call line becomes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rebase.py" ...`:
   - `agents/rebase.md` (the call line and the description that names the script), `agents/tech-lead.md`, `commands/init.md` (Permissions), `commands/manage.md` (the Plugin-script statement naming `rebase.sh` in the `--with-prs` group and the Rebases scratch-name table row), `commands/upgrade.md` (the permissions-check text that names `rebase.sh` and its missing-rule list line), `references/manage/prs.md`, `references/manage/rework.md`, `docs/guide.md` (the rebase agent row);
   - `scripts/rebases.py`: the docstring and comments that name `rebase.sh`, and the `.sh`-form regex stays accepting both forms; the `rebase_sh` helper keeps its name unless the implementer finds a reason;
   - `commands/upgrade.md` allow-rule check list: the `rebase.sh` entry names `rebase.py`. The `allow` table already emits both forms and is not edited here.
   - Any site the search finds beyond this list takes the same rule. The implementer lists every file edited.
4. **Tests.** Every test that runs the script or names it changes to the `.py` (a test of the changed script runs `scripts/rebase.py`; others keep their expected values): `tests/acceptance/test_rebase.py` (every `s.run("scripts/rebase.sh", ...)`, the usage-prefix assertions, the callee-name assertion on the `graph` failure message, and the signal test that finds the script process in `/proc/<pid>/cmdline`, which must match the `python3 .../rebase.py` command line), `tests/acceptance/test_rebases.py` (the stub written as `rebase.sh` into the copied plugin dir becomes `rebase.py`, since a copied real `rebase.py` would otherwise win over a `.sh` stub, and the `head of <child> not recorded` stderr text), `tests/acceptance/test_allow_coverage.py` (the `collect_calls` case that holds a `rebase.sh` call line). Search `tests/acceptance/` and `bot/tests/` for any other test that names the script; those take the same rule. The Layouts text assertions of the design name no `rebase` entry.
5. **Delete** `scripts/rebase.sh`. `origin.commit` in the model is the PR base tip (a reviewer checks it).

**Out of scope:** `migrations/*.sh` and `migrations/*.md` (frozen; none names `rebase`); the `allow` table; the ports of `graph`, `push`, and `checkout`; any change to what `rebase` decides, prints, or exits with; changing `rebases.py` behavior beyond names in text.

## Diagrams

Changes a core control loop and a state machine (the replay loop over a stack, force-pushing bottom-up, with a stop at the first failure):

```mermaid
stateDiagram-v2
  [*] --> Args: argv, REPO.md
  Args --> Exit2: usage error (no checkout, no gh)
  Args --> Scratch: read phase begins
  Scratch --> Exit1: checkout scratch or fetch failed
  Scratch --> StackCheck: gh pr list, graph list (fork form)
  StackCheck --> Exit4: base mismatch or refusal (nothing pushed)
  StackCheck --> Child: all checks pass
  Child --> Replay: next child bottom-up
  Replay --> Exit3: conflict, rebase aborted
  Replay --> Verify
  Verify --> Exit1: own commit missing
  Verify --> Push: act: force-with-lease push
  Push --> Exit1: rejected, lease included
  Push --> Record: record pushedline then headSha
  Record --> Child: more children
  Record --> Exit0: none left
  Exit0 --> Cleanup
  Exit1 --> Cleanup
  Exit3 --> Cleanup
  Exit4 --> Cleanup
  Cleanup --> Action: abort rebase, remove scratch
  Action --> [*]: with --caller, last stdout line
```

## Acceptance criteria

- [ ] `tests/acceptance/models/rebase.json` loads without `ModelError`, is total, and `test_rebase_model.py` passes on both the `sh` impl (the base's `rebase.sh` via `old_scripts`, once the `.sh` is deleted) and the `py` impl; every exit code of the header (0, 1, 2, 3, 4) and every row of the header's `action:` table is the result of at least one transition
- [ ] The model's `origin.commit` is the PR base tip and its `origin.path` is `scripts/rebase.sh`; at the base commit the model test passes with the `.py` absent and generates no `py` tests
- [ ] A clean stack of two children replayed onto a moved parent: both pushes happen bottom-up, each with the lease on the child's step-1 origin tip, stdout carries one `pushed <child> <sha> from <old>` line per push, and exit is 0; the pushed branch holds the child's own commits in order on top of the new parent tip (a test reading origin's refs, run for `.py`)
- [ ] A conflict in the second child: exit 3, the first child pushed and the second not, the scratch rebase aborted, the scratch removed, and the `stopped` child is the one the `action: rebase-agent from <child>` line names (test fails if the abort or the removal is skipped, or if a push of the conflicted child happens)
- [ ] Nothing is pushed on a stack-check mismatch: for each mismatch rule in Scope item 1 (one table row each) the exit is 4, origin's refs are unchanged, and the line reads `base-mismatch <child>: <cause>; unprocessed above: ...`. A mismatch found while a lower child is clean still pushes nothing (the check completes before the first push). A test fails when a push precedes the full check
- [ ] A push rejected because origin moved the child after step 1 exits 1 with the children below already pushed, those above not, and the moved child's origin tip unchanged (the lease is a `--force-with-lease=<child>:<tip>`, not a bare `--force` and not a lease without the expected value); a test using plain `--force` fails
- [ ] Verify rejects a replayed branch that lost one of the child's own commits and accepts one where git dropped a commit patch-identical to a commit already on the new parent; a commit whose message, author, or author date differs from the child's own commit is rejected (matched by author, author date, and message, in order, not by subject alone)
- [ ] The fork form with `--caller behind` refuses (exit 4, `action: needs-you`, nothing pushed) for each of: merge state neither DIRTY nor BEHIND, zero or several graph rows for the branch, a row whose status is `awaiting_merge` or anything but `in_review`, and an origin tip that is not the `--expect` tip. Other fork-form mismatches exit 4 with `action: rebase-agent whole-stack`. A graph that cannot be read exits 1
- [ ] Each `--caller` value ends stdout with exactly one `action:` line from the header's table, printed after any `cleanup:` line, and with no `--caller` there is no `action:` line and `checkpoint.json` is untouched; `--caller behind` without the fork form and the fork form with another caller exit 2 with nothing on stdout
- [ ] With `--caller`, after each `pushed` line `openPRs.<PR>.headSha` in `checkpoint.json` is the pushed sha and other keys are kept; a missing or duplicate graph row, a non-numeric `pr` cell, or an unreadable checkpoint leaves it unwritten, prints one stderr line `rebase.py: head of <child> not recorded: ...`, and changes neither exit code nor action line
- [ ] SIGTERM during a run (sent while the `gh` stub runs) exits 1, moves no ref, removes the scratch, and with `--caller` prints exactly `action: needs-you`; a scratch that cannot be removed prints a `cleanup:` line and leaves the exit code unchanged. The signal test finds the script by its `python3 ... rebase.py` command line (at the base the `.sh` form is what it finds)
- [ ] A callee that exits non-zero (the `checkout` scratch call, the `graph` list call, the `push` call) ends with `failed <child>: ...` and exit 1, naming the callee by its `.py` form; usage errors name `rebase.py:` in the prefix and the usage lines; no stdout or stderr line of the script names `rebase.sh`
- [ ] `rebases.py` records a head from a `rebase.py: head of <branch> not recorded` line and still from the `rebase.sh:` form (a test feeds each form; the resolver ticket's test may already hold it, then this criterion is met by that case staying green)
- [ ] The statements and call lines in `agents/`, `commands/`, `references/`, `docs/`, and the `rebases.py` and `upgrade.md` allow-check text that named `rebase.sh` name `rebase.py`, and no prompt or doc call line runs `bash` on it; no `scripts/rebase.sh` file remains, and no file outside `migrations/` names `rebase.sh` except where a test pins the old-form parser (review-checked text; `test_allow_coverage.py`, run on the edited prompts, proves each call line is covered by an allow rule)
- [ ] The module docstring of `rebase.py` equals the base header of `rebase.sh` with only the script name changed (a test compares the two with `rebase.sh` replaced by `rebase.py`, the base text read from `old_scripts`)
- [ ] Every other pre-existing test of `rebase`, `rebases.py`, and the prompts keeps its assertions; the implementer lists each test file edited and the edit
- [ ] The full acceptance suite (`scripts/test-parallel.sh`), `test_allow_coverage.py`, `test_load_budget.py`, and `commands.lint` pass; `python3 -m py_compile scripts/rebase.py` passes
- [ ] No INVARIANTS.md regressions

## Open questions

none
