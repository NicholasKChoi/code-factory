# ENG-005: Add migration 005 and checkout.sh convert (task worktrees become clones)

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M1
- **Priority**: high
- **Risk**: high
- **Invariants**: State upgrades are never skipped (`migrations/**`, `templates/**`: the migration is `required: yes` and `stateVersion` is bumped in the same change); Rules agree across agents (the `checkout.sh` header states `convert`'s exit codes and output lines as the other subcommands do; upgrade.md's `normal-shell:` handling is what the migration relies on); Merging stays gated (`scripts/**`: no `gh` call)
- **Unverified assumptions**: `git clone -q --no-checkout --single-branch -b <branch> <local path>` leaves HEAD at `refs/heads/<branch>` as the only local branch, and its `refs/remotes/origin/*` mirror the source's local branches; after the clone's `.git` directory replaces a worktree's `.git` file, `git reset -q` rebuilds the index from HEAD and leaves the work tree files (tracked edits and untracked) untouched; a linked worktree's `.git` file holds a `gitdir: <common>/worktrees/<name>` line, and `git rev-parse --git-common-dir` from the worktree gives `<common>`; `/proc/self/mountinfo` field 5 is the mount point with spaces written as `\040` (the sandbox's real read-only bind mount of a `.git` file cannot be produced by a test, so `CODE_FACTORY_MOUNTINFO` fakes the table); `mv` of a directory within one filesystem and `rm -rf` of an admin dir behave as usual, and `rm -rf` fails on a read-only `.git/worktrees` (faked by a test, not a real sandbox mount); `allow.sh` is idempotent over rules already present; git records an in-progress rebase, merge, cherry-pick, or revert of a linked worktree in that worktree's admin dir (`<common>/worktrees/<name>`: `rebase-merge`, `rebase-apply`, `MERGE_HEAD`, `CHERRY_PICK_HEAD`, `REVERT_HEAD`), not in the common dir (the test makes the `rebase-merge` dir by hand rather than running a real rebase)
- **LOC estimate**: ~200 (`scripts/checkout.sh` `convert` subcommand with its six-row classification and header lines; `migrations/005-task-clones.sh` wrapper with opt-in detection; `templates/REPO.md` two lines; business logic only)
- **Depends on**: ENG-003
- **On merge**: none
- **Source**: M1 criteria M1.5 and M1.2 (migration); design/M1.md sections "`scripts/checkout.sh`" (Contracts: checkout walk, tag of a clone, exit codes, stdout lines), "`migrations/005-task-clones.sh`", "Behavior rules" for `convert`, "Harness coverage (M1.2)" row `test_task_clones_migration.py`, "Defaults" (opt-in detection, `convert` clone method, unbounded walk, `CODE_FACTORY_MOUNTINFO`, skipping a worktree whose branch differs from its path or with an operation in progress), Contracts exit code 5 row

## Context

After M1 every task and scratch checkout is a clone, but a repo that ran earlier versions has task checkouts under `<worktreeRoot>/` that are linked worktrees of the code repo; `checkout.sh task` exits 5 on those, so without a conversion the factory cannot continue on in-flight tasks. This ticket adds the `convert` subcommand to `scripts/checkout.sh` and `migrations/005-task-clones.sh`, which runs `convert` (and, for owners who opted into permission rules at init, `allow.sh` first). The risk is losing an owner's work: the swap rewrites the `.git` of every in-flight checkout, and the order of steps decides whether committed, local-only, and uncommitted work survive a failure, which is why the design fixes that order. It rewrites every user's checkouts, the same class as `scripts/migrate-state.sh` (a `criticalPaths` entry).

Legacy task worktrees were made by the agents at `origin/main` with `git worktree add -b <branch> "$FACTORY_DIR/<worktreeRoot>/<branch>"` (implementer, docs) or `git worktree add "$FACTORY_DIR/<worktreeRoot>/<branch>" <branch>` (acceptance-test), so a legacy task worktree sits at `<root>/<branch>` on branch `<branch>`; scratch ones (review, suite, rebase, babysitter, ticket) are detached. Two legacy shapes break that pattern and are skipped rather than converted, because converting either could lose or misfile work: a worktree on a branch other than its path (only a manual `git checkout` makes one), and a worktree with a git operation in progress (a task worktree mid-rebase is detached, so the detached row would otherwise delete it). A branch can have any number of `/` segments, which is why the design's `convert` now finds legacy worktrees with the unbounded checkout walk rather than a depth-2 scan.

This ticket must start only after ENG-003 is `integrated`: it reuses that ticket's `checkout.sh` helpers (REPO.md and code-repo resolution, the checkout walk, the clone git config table, the code repo's origin URL, the origin-ref fallback) and the `allow.sh` `checkout.sh` rule. Read ENG-003's merged `scripts/checkout.sh` for the helper names; the names are the implementer's choice there and are not fixed here. ENG-003 depends on ENG-001, so the fixture (`Scratch.legacy_worktree`) and `commands.acceptance` exist by then, and acceptance-test writes `tests/acceptance/test_task_clones_migration.py` for this ticket.

## Scope

Files: `scripts/checkout.sh` (new `convert` subcommand, usage header, dispatch, and the exit 5 message when item 2 requires it), `migrations/005-task-clones.sh` (new), `templates/REPO.md`, `CHANGELOG.md`. Follow `scripts/migrate-state.sh` for the in-place `.git` swap and its mount check, and `migrations/001-state-clone.sh` for the shape of a `.sh` migration wrapper. The behavior is fixed by design/M1.md "Contracts" for `checkout.sh` (checkout walk, tag of a clone, exit codes, stdout lines), "Behavior rules" `checkout.sh convert` table, and "`migrations/005-task-clones.sh`"; read them, they are not repeated here. The scratch and clean ticket (ENG-004) also extends `checkout.sh`'s header and dispatch; whichever merges second rebases.

1. (respec 1) `checkout.sh convert <FACTORY_DIR>`: the header documents the signature, exit codes 0, 1, 2, and 3 with their `convert` meanings (2: wrong argument count or no `REPO.md` in `<FACTORY_DIR>`; 3: a legacy `.git` file is a mount point, `normal-shell:`), and the `converted`, `removed`, `skipped`, `cleanup:`, and `normal-shell:` output lines, with the design's exact list of `skipped` reasons (`other repo`, `broken worktree link`, `operation in progress`, `branch differs from path`; no others). The header states that `removed` deletes a detached legacy worktree's directory with whatever it holds, uncommitted files included (no dirty-tree guard: the design treats it as an old scratch), and that `CODE_FACTORY_MOUNTINFO` is a test-only override. `convert` reuses ENG-003's helpers for REPO.md `worktreeRoot` and code-repo resolution (`code-repo.sh`), the checkout walk, the code repo's origin URL (no origin remote is exit 1 naming the code repo, per the design's general rule), the clone git config table (applied to the converted `.git`), and the origin-ref fallback. It does not use ENG-003's `.tmp-<slug>@<leaf>-XXXXXX` tmp dir or its clone helper: `convert` builds in `<worktree>/.cf-convert.XXXXXX` with a single-branch clone, as the design says.
2. Scan, mount check, classification, and conversion order as the design table's "ordering", "operation in progress", "branch differs from path", "branch worktree of the code repo", "leftover `.cf-convert.*`", "detached worktree", "worktree of a different repo", "broken link", "no legacy worktrees", and "failure converting one" rows define them:
   - (respec 1) The scan is the design's checkout walk over `<root>` (ENG-003's helper): symlinks skipped, `.tmp-*` entries directly under `<root>` skipped, an entry with a `.git` is not descended into, and other dirs are descended into with no depth limit, so `debug/<id>` and a three-segment `a/b/c` are found. Of the checkouts it yields, those whose `.git` is a file are legacy worktrees; clones (`.git` a directory) are ignored. Conversion goes in sorted path order.
   - The mount table is read from `$CODE_FACTORY_MOUNTINFO` when set, else `/proc/self/mountinfo` (field 5, `\040` as space). Any legacy `.git` file the walk found that is a mount point stops the run before any change with `normal-shell:` and the `bash '<checkout.sh>' convert '<FACTORY_DIR>'` command on stdout, exit 3.
   - (respec 2) Classification: each legacy worktree is judged by the first matching row, in this fixed order: broken link (gitdir missing), other repo (common dir is not the code repo's), operation in progress, detached, branch differs from path, branch worktree. So a detached worktree mid-rebase is skipped, not removed, and a broken or other-repo worktree is never inspected for an operation or a branch.
   - (respec 2) Operation in progress: the worktree's admin dir `<common>/worktrees/<name>` holds any of `rebase-merge`, `rebase-apply`, `MERGE_HEAD`, `CHERRY_PICK_HEAD`, `REVERT_HEAD`. Prints `skipped <path> (operation in progress)` and then the design's `cleanup:` line for that row (it names the path, says to finish or abort the operation, and gives the `bash '<checkout.sh>' convert '<FACTORY_DIR>'` rerun command). Nothing is touched: the worktree, its `.git` file, and its admin dir stay.
   - (respec 2) Branch differs from path: HEAD is `refs/heads/<X>` and `<X>` is not the path branch (the worktree's path relative to `<root>`), including when that path is not a valid branch name. Prints `skipped <path> (branch differs from path)` and then the design's `cleanup:` line for that row (it names the path, `<X>`, and the path branch, says to switch to the path branch or move the work out and delete the worktree, and gives the rerun command). Nothing is touched: the worktree, its admin dir, its uncommitted files, and the code repo's `refs/heads/<X>` stay. The design fixes both `cleanup:` texts; use them as written there.
   - (respec 2) The branch converted is the worktree's HEAD branch, which by the order above equals the path branch.
   - A branch worktree is converted in place in the design's five steps (tmp clone with `--no-checkout --single-branch -b <branch>` inside the worktree; in the tmp clone full `remote.origin.fetch`, every `refs/remotes/origin/*` deleted, `remote.origin.url` set to the code repo's origin URL, config table applied, tag `code-factory.checkout=task` with no `code-factory.project` (a valid task tag under the design's tag-of-a-clone rule), no upstream; `.git` swap then `git reset -q`; `git fetch --prune origin` best effort with the code repo's origin refs as fallback; removal of the code repo's admin dir `<common>/worktrees/<name>` with `cleanup: rm -rf '<dir>'` when it fails). End state meets the clone contents contract from design "Clone contents".
   - Failure handling per the design: steps 1 and 2 leave the `.git` file in place and remove the tmp dir; a failed `mv` in step 3 restores the `.git` file's original `gitdir:` line before exit 1; steps 4 and 5 never fail the run; the first failing worktree exits 1 and earlier conversions stay. (respec 2) A skip is not a failure: it does not change the exit code, and the run goes on to the next worktree.
   - (respec 2) Repeat runs: a run after a successful one converts and removes nothing, and prints again the same `skipped` and `cleanup:` lines for every worktree still skipped (no state records a skip). Once the owner fixes a skipped worktree per its `cleanup:` line, a rerun converts or removes it by the usual rows.
   - The code repo's local task branches are left in place.
   - (respec 1) Output: stdout carries only the contracted lines (`converted`, `removed`, `skipped`, `cleanup:`, `normal-shell:` and its command); every warning and error goes to stderr prefixed `checkout.sh: `.
   - (respec 2) Exit 5 handoff: a worktree `convert` skips stays a legacy worktree after the state is at version 5, so `task`, `scratch`, `fetch`, and `remove` at it still exit 5, and per the design's exit-code 5 row their stderr message names both `/code-factory:upgrade` and the `bash '<checkout.sh>' convert '<FACTORY_DIR>'` rerun. ENG-003 (`task`, `fetch`, `remove`) and ENG-004 (`scratch`) write that message; if at this ticket's base it does not name the `convert` rerun, this ticket adds it to that message in `scripts/checkout.sh` for every subcommand that exits 5.
3. `migrations/005-task-clones.sh`: line 2 `# required: yes`, usage `005-task-clones.sh <state-dir>`, within its first five lines. Steps in this order, because a `normal-shell:` handoff reruns only `convert` and `/code-factory:upgrade` then continues from the next migration, so anything after `convert` could be skipped for good:
   - Opt-in detection, then `allow.sh` when opted in: the owner opted in when `<code repo>/.claude/settings.local.json` exists and any `permissions.allow` entry matches `^Bash\(bash .*/scripts/(graph|lock)\.sh \*\)$` (any plugin path). When opted in, run `allow.sh <code repo>` so the `checkout.sh` rule is added, with `--with-run` when an entry also matches `^Bash\(bash .*/scripts/run\.sh \*\)$`. A missing file, unparsable JSON, or no match means not opted in: `allow.sh` is skipped and nothing is printed about it. The code repo is `bash code-repo.sh <state-dir>`.
   - (respec 1) `allow.sh`'s output: when opted in, its stdout (the `<path>: added N rule(s)` line and one line per added rule) is passed through unchanged to the migration's stdout, before any `convert` line, and its stderr goes to the migration's stderr. upgrade.md shows a migration's output, so the owner sees which rules were added. If `allow.sh` fails, the migration prints `cleanup: bash '<allow.sh path>' [--with-run] '<code repo>'` on stdout (upgrade.md collects `cleanup:` lines from the shown output) and goes on.
   - Then run `checkout.sh convert "$1"`, passing its stdout and stderr through. The migration's exit code is always `convert`'s (3 stays 3 so upgrade.md hands off), whatever `allow.sh` did.
   - Idempotent: a second run converts nothing and adds no rule.
4. `templates/REPO.md`: `stateVersion: 5`, and the `worktreeRoot` comment becomes `# task and scratch checkouts (clones), relative to the state dir (gitignored there)`. The field name does not change, so no reader changes.
5. `CHANGELOG.md` `## Unreleased` entry for migration 005 and `convert`.
6. Docs made untrue by this change: the `templates/REPO.md` `worktreeRoot` comment (item 4, which says "task worktrees"). `scripts/migrate-state.sh`'s header mentions task worktrees under `worktrees/` as untouched files; that stays true for migration 001 and is not edited. The prompts' statements about worktrees (`references/common.md`, `commands/manage.md`, `commands/init.md`, agents, `docs/guide.md`) belong to ENG-006 and are out of scope here. Existing tests: the search found none in `bot/tests` that depend on `stateVersion`, `state-version.sh`, `allow.sh`, `worktreeRoot`, or any migration; (respec 1) any test a sibling ticket adds in `tests/acceptance` that pins the template's `stateVersion` or `worktreeRoot` comment gets the new value. The only new test file is `tests/acceptance/test_task_clones_migration.py`, written by acceptance-test.

**Out of scope:** `scratch`, `clean`, `task`, `fetch`, `remove` (other tickets); any prompt, `docs/guide.md`, or `init.md` change; `init-state.sh`; deleting the code repo's local task branches; the code repo's `.claude/worktrees`; any `gh` call or push; changing the `worktreeRoot` field name.

## Diagrams

Crosses components (the migration, `allow.sh`, `checkout.sh`, the code repo, and each checkout). Data flow:

```mermaid
flowchart LR
  Up[/code-factory:upgrade/]
  M[migrations/005-task-clones.sh]
  A[allow.sh]
  C[checkout.sh convert]
  Code[code repo .git]
  Set[(code repo<br/>.claude/settings.local.json)]
  W[legacy worktree under worktreeRoot]
  Up -- "state dir" --> M
  M -- "exit code = convert's; allow.sh then convert output" --> Up
  M -- "reads allow rules (opt-in)" --> Set
  M -- "1: run first when opted in" --> A
  A -- "adds checkout.sh rule" --> Set
  M -- "2: state dir" --> C
  Code -- "tmp clone, origin refs fallback" --> C
  C -- "new .git directory, reset" --> W
  C -- "rm -rf admin dir worktrees/name" --> Code
```

`convert` for one branch worktree is an order-sensitive path (read, act, record):

```mermaid
flowchart TD
  subgraph read
    S[checkout walk over root, unbounded depth, keep .git files] --> MT{any .git file is a mount point}
    MT -- yes --> NS[print normal-shell, exit 3, change nothing]
    MT -- no --> K[classify, first match: broken link, other repo, operation in progress, detached, branch differs from path, branch worktree]
    K -- "broken, other repo, operation, branch differs" --> SK[print skipped and cleanup, touch nothing, next worktree]
    K -- detached --> RD[rm -rf dir and admin dir, print removed]
  end
  subgraph act
    K -- branch worktree --> T1[tmp clone in worktree .cf-convert.XXXXXX, config, tag task, drop origin refs]
    T1 -- fails --> F1[remove tmp, .git file kept, exit 1]
    T1 --> SW[remove .git file, move tmp .git in, git reset -q]
    SW -- mv fails --> F2[rewrite original gitdir line, exit 1]
    SW --> FE[fetch --prune origin, else code repo origin refs]
    FE --> RM[rm -rf code repo worktrees/name]
  end
  subgraph record
    RM -- ok --> P[print converted path branch]
    RM -- fails --> CL[print cleanup rm -rf, then converted]
  end
```

## Acceptance criteria

Tests live in `tests/acceptance/test_task_clones_migration.py` on the fixture, using `Scratch.legacy_worktree`. (respec 3) `legacy_worktree(None)` always lands at `<root>/scratch-legacy`, so a test needing two detached worktrees creates the second by hand. Each test below fails against an implementation that breaks the rule it names. A case whose outcome depends on starting state asserts that state first (the `.git` file is a file, the stale branch exists in the code repo, and so on).

- [ ] Converting a branch worktree keeps all of the owner's work: a committed change, a commit that exists only on the task branch, a modified tracked file, and an untracked file are all present after `convert`, with the same content, and `git log` of the branch is the same. The worktree path is now a directory-`.git` clone: `git rev-parse --git-common-dir` from it is inside the path, and the code repo's `.git/worktrees/<name>` is gone. Output has one `converted <path> <branch>` line.
- [ ] A converted clone meets the clone contents contract: HEAD is `refs/heads/<branch>`, no local branch exists but `<branch>`, no `refs/remotes/origin/*` names a branch that exists only as a local branch of the code repo (the test creates such a branch and asserts it exists in the code repo first), there is no `objects/info/alternates`, and no upstream is set for the branch. A test fails if the clone keeps the code repo's remote-tracking refs or starts on the code repo's HEAD branch.
- [ ] (respec 1) A converted clone's own `.git/config` carries `code-factory.repo` (the code repo), `code-factory.checkout=task` and no `code-factory.project`, `remote.origin.url` equal to the code repo's origin URL (not its path), the full `remote.origin.fetch` refspec, and `user.name`/`user.email` only when the code repo has them. `locate.sh` run inside it prints the factory dir.
- [ ] Origin refs after conversion: with origin reachable, `refs/remotes/origin/*` match origin (including a branch pushed to origin after the worktree was made). With origin made unreachable, `convert` still succeeds, and the clone's `refs/remotes/origin/*` come from the code repo's own `refs/remotes/origin/*`, still omitting local-only branches. Exit 0 in both.
- [ ] (respec 1) Walk: a nested `debug/<id>` worktree and a three-segment `a/b/c` worktree are both found and converted; a test fails if the scan stops at a fixed depth. A legacy worktree reached only through a symlink under `<root>` (its real path outside `<root>`) is not converted and keeps its `.git` file. A `.tmp-*` entry directly under `<root>` holding a `.git` file is untouched and gets no output line. Multiple legacy worktrees convert in sorted path order.
- [ ] A detached legacy worktree (`legacy_worktree` with branch `None`) with no operation in progress is deleted with its admin dir and prints `removed <path>`. A worktree of a different repo prints `skipped <path> (other repo)` and is untouched. (respec 3) A worktree whose gitdir is missing, or whose `.git` file has no parseable `gitdir:` line, prints `skipped <path> (broken worktree link)` followed by the `cleanup:` line, and is untouched.
- [ ] (respec 2) Branch differs from path (the design's recipe: `legacy_worktree("eng-a")`, then `git switch -c eng-b` in it, plus an uncommitted file): `convert` prints `skipped <path> (branch differs from path)` and then a `cleanup:` line naming the path, `eng-b`, and `eng-a` and the `convert` rerun command, as the design's row words it; the `.git` file, the admin dir, the uncommitted file, and the code repo's `refs/heads/eng-b` are unchanged; exit 0. A test fails if the worktree is converted on either branch. A worktree whose path is not a valid branch name is skipped the same way.
- [ ] (respec 2) Operation in progress (the design's recipe: a detached `legacy_worktree(None)` with a `rebase-merge` dir made by hand in its admin dir): `convert` prints `skipped <path> (operation in progress)` and then the design's `cleanup:` line for that row; the worktree, its `.git` file, and its admin dir still exist; exit 0. A test fails if the worktree is removed by the detached row. Each other marker (`rebase-apply`, `MERGE_HEAD`, `CHERRY_PICK_HEAD`, `REVERT_HEAD`) also skips it, as rows of one table, and a branch worktree holding a marker is skipped rather than converted.
- [ ] (respec 2) Judging order: a worktree that matches two rows gets the earlier row's outcome (broken link before other repo before operation in progress before detached before branch differs from path before branch worktree); the cases above where two rows match (a detached worktree with an operation in progress, a branch worktree with an operation in progress) fail a test if the later row wins. Every `skipped` line's reason is one of the design's four; no other reason text appears.
- [ ] (respec 2) Skips do not change the outcome of the run: a run with one skipped worktree and one convertible branch worktree converts the latter, prints both, and exits 0. A rerun repeats the same `skipped` and `cleanup:` lines and converts nothing more. After the test follows the `cleanup:` step (switches the worktree back to its path branch, or removes the operation marker), a rerun converts (or, when detached, removes) it.
- [ ] (respec 2) Exit 5 handoff after a skip: with a worktree left skipped, `checkout.sh task <PROJECT_DIR> <path branch>` at it exits 5, and its stderr names both `/code-factory:upgrade` and the `bash '<checkout.sh>' convert '<FACTORY_DIR>'` command.
- [ ] A leftover `.cf-convert.*` dir in a worktree (an interrupted earlier run) is removed before the conversion and none remains afterwards.
- [ ] Mount check: with `CODE_FACTORY_MOUNTINFO` pointing at a table that lists a legacy worktree's `.git` as a mount point (with a space in the path covered as `\040`), `convert` prints `normal-shell:` and the `bash '<checkout.sh>' convert '<FACTORY_DIR>'` command, exits 3, and changes nothing, including worktrees earlier in sorted order that are not mount points. (respec 1) A nested worktree's `.git` listed as a mount point stops the run the same way. With a table that lists no such mount, conversion proceeds. A test fails if the check runs after the first conversion.
- [ ] Failure safety, each its own test. A failure in the tmp clone or config step (for example the code repo made unreadable, or the tmp dir uncreatable) exits 1, leaves the `.git` file and the work tree byte-for-byte as before, leaves no `.cf-convert.*`, and a rerun after the cause is fixed converts it. A failed move of the new `.git` after the old `.git` file is removed restores the `.git` file with its original `gitdir:` line and exits 1. An earlier worktree already converted stays converted when a later one fails, and exit 1 stops at the first failure.
- [ ] A failed removal of the code repo's admin dir (the test makes it fail) does not fail the run: it prints `cleanup: rm -rf '<dir>'` and `converted <path> <branch>` and exits 0. A failed origin fetch is not a failure (see the origin-refs criterion).
- [ ] (respec 1) `convert` when the code repo has no origin remote and a legacy branch worktree exists exits 1 with a `checkout.sh: ` stderr message naming the code repo, and the worktree's `.git` file and work tree are unchanged.
- [ ] (respec 2) Idempotent and quiet: a second `convert` run after a success that skipped nothing, a run with no legacy worktrees, and a run with `<root>` missing print nothing and exit 0. A `convert` run with no `REPO.md` in `<FACTORY_DIR>` exits 2. The code repo's local task branches still exist after conversion.
- [ ] After conversion, `checkout.sh task <PROJECT_DIR> <branch>` at the converted path prints `reused` or `updated` (not exit 5, and not exit 1 for an untagged or non-task clone), so the converted checkout is usable by the rest of the factory. (respec 3) After the test has converted every worktree it made, `<code repo>/.git/worktrees` holds no entry for any converted or removed worktree (the empty directory may remain).
- [ ] (respec 1) Migration and version: `migrations/005-task-clones.sh` has `required: yes` within its first five lines. The template's `stateVersion` equals the highest `NNN-` number among `migrations/`, and `state-version.sh` on a state dir whose `REPO.md` is a copy of `templates/REPO.md` exits 0. With that copy's `stateVersion` set to 4, `state-version.sh`'s output contains a line for `005-task-clones.sh` marked `required` (a contains check, so a later migration's lines do not break it). `templates/REPO.md`'s `worktreeRoot` comment says task and scratch checkouts are clones, and the field is still named `worktreeRoot`.
- [ ] The migration passes `convert`'s exit code and output through: a run that converts prints the `converted` line and exits 0; a run under the mount-table stub prints `normal-shell:` and exits 3; a `convert` failure exits 1.
- [ ] Opt-in detection, one case each: a `settings.local.json` with a `graph.sh` rule at an old plugin path gains the `checkout.sh` rule (and the other always-allowed rules at the current path) and gets no `run.sh` rule; with an old-path `lock.sh` rule only, likewise; with a `run.sh` rule also present, the `run.sh` rule at the current path is added too (`--with-run`); a file with no graph, lock, or run rule, an unparsable file, and no file are all left byte-for-byte unchanged (no file stays absent), with nothing printed about `allow.sh`. A rule whose path does not match the pattern (for example a `graph.sh` rule without the trailing `*`) does not opt in.
- [ ] (respec 1) `allow.sh` output: when opted in, the migration's stdout carries `allow.sh`'s `added` line and its rule lines unchanged, and they come before the first `convert` line; when not opted in, no `allow.sh` line appears.
- [ ] Ordering and `allow.sh` failure: when `convert` exits 3, the settings file already has the `checkout.sh` rule (the `allow.sh` step ran first). When `allow.sh` fails (the test makes it fail), the migration prints `cleanup: bash '<allow.sh path>' [--with-run] '<code repo>'` on stdout (with `--with-run` only when the run rule matched), still runs `convert`, and exits with `convert`'s code. A second full run adds no rule and converts nothing.
- [ ] `convert` and the migration make no `gh` call and no push: a test runs the cases above with the fixture's stub `gh` set to fail on any call and shows none is made.
- [ ] Usage: `convert` with no or a wrong number of arguments exits 2 with a `checkout.sh: `-prefixed message on stderr; stdout carries only the contracted lines, and every warning and error goes to stderr with that prefix.
- [ ] (respec 1) `CHANGELOG.md` `## Unreleased` has an entry for migration 005. `commands.lint` passes (it runs `bash -n` on every `scripts/*.sh` and `migrations/*.sh` one file at a time, so both new shell files are checked), and `commands.unit` and `commands.acceptance` pass. Pre-existing acceptance tests keep their assertions, except any that pins the template's `stateVersion` or the `worktreeRoot` comment, which get the new value.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-14

- Underspecified: the scan was a depth-2 search (the design now uses the unbounded checkout walk, skipping symlinks and root-level `.tmp-*`); `bash -n a b` checked only the first file; the `stateVersion` criterion pinned 5 and a whole `state-version.sh` output that a later migration breaks; `allow.sh`'s stdout in the migration was unstated; the header's exit codes left out 2; `convert` was told to reuse `.tmp-*` handling it does not use; no-origin and the `removed` deletion were not stated.
- Changed: Scope items 1 to 3 and 6, the walk, mount-check, config-tag, no-origin, `allow.sh` output, version, and lint criteria (tagged `respec 1`), the read-phase diagram node, and one designer question on a HEAD branch that differs from the path.
- Branch work: none exists for this ticket; nothing to keep.

## Re-spec 2 - 2026-11-14

- Underspecified: the ticket did not say which branch `convert` uses when HEAD differs from the path, and had no row for a worktree with a git operation in progress (a mid-rebase task worktree is detached and would have been deleted), no judging order across rows, no exact skip-reason list, and no rule for skips on repeat runs or for the exit code; the designer's answer in design/M1.md now fixes all of these and makes the exit 5 message also name a `convert` rerun.
- Changed: Scope items 1 and 2 (skip reasons in the header; classification order, the operation-in-progress and branch-differs rows, skips leave the exit code alone, repeat runs reprint skips, exit 5 message), Context, Unverified assumptions, the read-phase diagram, and criteria tagged `respec 2`; the designer question is removed.
- Branch work: none exists for this ticket; nothing to keep.

## Re-spec 3 - 2026-11-14

- Underspecified: the post-conversion criterion said `.git/worktrees` does not exist, but `rm -rf` of the admin dir leaves the empty directory; a `.git` file with no `gitdir:` line was unclassified; the fixture's detached path is fixed.
- Changed: the `checkout.sh task` criterion now says the directory holds no entry for converted or removed worktrees; the broken-link criterion covers an unparseable `.git` file; a fixture note on `legacy_worktree(None)`.
- Branch work: none exists for this ticket; nothing to keep.

## Rework 1 - 2026-11-14 (rebase)

Caused only by rebasing onto sibling ENG-004 (merged as squash on origin/main 41da798). No defect in this task's own diff. Gates passed earlier: review APPROVE at b751917; acceptance-test PASS at f121f20.

Findings:
- `CHANGELOG.md` and `scripts/checkout.sh` (header, usage text, dispatch, shared helpers) conflict with ENG-004's `scratch`/`clean` subcommands and its helper moves (`project_of`, `refuse_holding_checkouts`, `remove_path`).

Required fixes:
- [x] Rebase `eng-005-migration-005-task-clones` onto `origin/main`, resolving both conflicts so `task`, `fetch`, `remove`, `scratch`, `clean`, and `convert` all work; keep both CHANGELOG entries; reuse ENG-004's shared helpers where convert duplicates them only if behavior is unchanged.
- [x] Run lint, unit, and the full acceptance suite (including test_checkout.py and test_task_clones_migration.py); all must pass.
- [x] (rebase) Delete the line `self.assertNotIn("checkout.sh convert", header)` in `tests/acceptance/test_checkout.py` `ScratchDocsTest.test_header_documents_scratch_and_clean_with_the_closed_reason_list`. It only recorded ENG-004's own scope and is stale now that this ticket's scope item 1 documents `convert` in the header. Change no other existing assertion; then rerun the full acceptance suite.

## Rework 2 - 2026-11-14 (babysit)

CI check "Acceptance tests" on PR #37 failed at d3638a8 (233 ran, 1 failure); it passed locally in every earlier gate, so it depends on the environment (GitHub runner git version or config). Earlier gates passed: review APPROVE (b751917, delta d3638a8), acceptance-test PASS (f121f20), suite PASS (d3638a8).

Findings:
- `tests/acceptance/test_task_clones_migration.py` `ConvertBranchWorktree.test_origin_refs_come_from_origin_including_a_branch_pushed_after_the_worktree`: AssertionError, the converted clone's refs list contains `refs/remotes/origin/HEAD` where the test expects `refs/remotes/origin/late` (first differing line; list is otherwise truncated in the log). Either the test's expected ref list is runner-dependent (origin HEAD symref present or not; default-branch handling) or convert's clone differs from `task` in how it drops/keeps origin refs.

Required fixes:
- [x] Reproduce under a clean git config (`GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null`, and a git matching CI's if available; check CI's git version from the run log) and find the actual difference.
- [x] Fix the root cause: if convert's ref set must match `task`'s, fix `scripts/checkout.sh`; if the expectation is environment-dependent, make the test independent of the environment without weakening what it pins (origin refs come from origin, including a branch pushed after the worktree).
- [x] Run lint, unit, and the full acceptance suite locally; all pass. Do not push.
