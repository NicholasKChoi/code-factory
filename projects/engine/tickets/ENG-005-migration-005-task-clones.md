# ENG-005: Add migration 005 and checkout.sh convert (task worktrees become clones)

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M1
- **Priority**: high
- **Risk**: high
- **Invariants**: State upgrades are never skipped (`migrations/**`, `templates/**`: the migration is `required: yes` and `stateVersion` is bumped in the same change); Rules agree across agents (the `checkout.sh` header states `convert`'s exit codes and output lines as the other subcommands do; upgrade.md's `normal-shell:` handling is what the migration relies on); Merging stays gated (`scripts/**`: no `gh` call)
- **Unverified assumptions**: `git clone -q --no-checkout --single-branch -b <branch> <local path>` leaves HEAD at `refs/heads/<branch>` as the only local branch, and its `refs/remotes/origin/*` mirror the source's local branches; after the clone's `.git` directory replaces a worktree's `.git` file, `git reset -q` rebuilds the index from HEAD and leaves the work tree files (tracked edits and untracked) untouched; a linked worktree's `.git` file holds a `gitdir: <common>/worktrees/<name>` line, and `git rev-parse --git-common-dir` from the worktree gives `<common>`; `/proc/self/mountinfo` field 5 is the mount point with spaces written as `\040` (the sandbox's real read-only bind mount of a `.git` file cannot be produced by a test, so `CODE_FACTORY_MOUNTINFO` fakes the table); `mv` of a directory within one filesystem and `rm -rf` of an admin dir behave as usual, and `rm -rf` fails on a read-only `.git/worktrees` (faked by a test, not a real sandbox mount); `allow.sh` is idempotent over rules already present
- **LOC estimate**: ~170 (`scripts/checkout.sh` `convert` subcommand and its header lines; `migrations/005-task-clones.sh` wrapper with opt-in detection; `templates/REPO.md` two lines; business logic only)
- **Depends on**: ENG-003
- **On merge**: none
- **Source**: M1 criteria M1.5 and M1.2 (migration); design/M1.md sections "`migrations/005-task-clones.sh`", "Behavior rules" for `convert`, "Harness coverage (M1.2)" row `test_task_clones_migration.py`, "Defaults" (opt-in detection, `convert` clone method, `CODE_FACTORY_MOUNTINFO`)

## Context

After M1 every task and scratch checkout is a clone, but a repo that ran earlier versions has task checkouts under `<worktreeRoot>/` that are linked worktrees of the code repo; `checkout.sh task` exits 5 on those, so without a conversion the factory cannot continue on in-flight tasks. This ticket adds the `convert` subcommand to `scripts/checkout.sh` and `migrations/005-task-clones.sh`, which runs `convert` (and, for owners who opted into permission rules at init, `allow.sh` first). The risk is losing an owner's work: the swap rewrites the `.git` of every in-flight checkout, and the order of steps decides whether committed, local-only, and uncommitted work survive a failure, which is why the design fixes that order. It rewrites every user's checkouts, the same class as `scripts/migrate-state.sh` (a `criticalPaths` entry).

This ticket must start only after ENG-003 is `integrated`: it reuses that ticket's `checkout.sh` helpers (REPO.md and code-repo resolution, the clone git config table, the origin-ref fallback, the `.tmp-*` handling) and the `allow.sh` `checkout.sh` rule. Read ENG-003's merged `scripts/checkout.sh` for the helper names; the names are the implementer's choice there and are not fixed here. ENG-003 depends on ENG-001, so the fixture (`Scratch.legacy_worktree`) and `commands.acceptance` exist by then, and acceptance-test writes `tests/acceptance/test_task_clones_migration.py` for this ticket.

## Scope

Files: `scripts/checkout.sh` (new `convert` subcommand, usage header, dispatch), `migrations/005-task-clones.sh` (new), `templates/REPO.md`, `CHANGELOG.md`. Follow `scripts/migrate-state.sh` for the in-place `.git` swap and its mount check, and `migrations/001-state-clone.sh` for the shape of a `.sh` migration wrapper. The behavior is fixed by design/M1.md "Behavior rules" `checkout.sh convert` table and "`migrations/005-task-clones.sh`"; read both, they are not repeated here. The scratch and clean ticket also extends `checkout.sh`'s header and dispatch; whichever merges second rebases.

1. `checkout.sh convert <FACTORY_DIR>`: header documents the signature, exit codes (0, 1, 3 meaning normal-shell), and the `converted`, `removed`, `skipped`, `cleanup:`, and `normal-shell:` output lines. Reuses ENG-003's helpers: root resolution from REPO.md `worktreeRoot`, the code repo via `code-repo.sh`, the code repo's origin URL, the clone git config table (applied to the converted `.git`), and the origin-ref fallback (fetch the code repo's `+refs/remotes/origin/*:refs/remotes/origin/*` when the origin fetch fails). A missing `REPO.md` in `<FACTORY_DIR>` is exit 2, as for the other subcommands.
2. Scan, mount check, and conversion order as the design table's "ordering", "branch worktree of the code repo", "leftover `.cf-convert.*`", "detached worktree", "worktree of a different repo", "broken link", "no legacy worktrees", and "failure converting one" rows define them:
   - The scan finds legacy worktrees (a `.git` that is a file) under the root to depth 2, so `debug/<id>` is found; entries that are clones (`.git` is a directory) are ignored; conversion goes in sorted path order.
   - The mount table is read from `$CODE_FACTORY_MOUNTINFO` when set, else `/proc/self/mountinfo` (field 5, `\040` as space). Any legacy `.git` file that is a mount point stops the run before any change with `normal-shell:` and the `bash '<checkout.sh>' convert '<FACTORY_DIR>'` command on stdout, exit 3. `CODE_FACTORY_MOUNTINFO` is a test-only override; the header says so.
   - A branch worktree is converted in place in the design's five steps (tmp clone with `--no-checkout --single-branch -b <branch>` inside the worktree; in the tmp clone full `remote.origin.fetch`, every `refs/remotes/origin/*` deleted, `remote.origin.url` set to the code repo's origin URL, config table applied, tag `task`, no upstream; `.git` swap then `git reset -q`; `git fetch --prune origin` best effort with the code repo's origin refs as fallback; removal of the code repo's admin dir `<common>/worktrees/<name>` with `cleanup: rm -rf '<dir>'` when it fails). End state meets the clone contents contract from design "Clone contents".
   - Failure handling per the design: steps 1 and 2 leave the `.git` file in place and remove the tmp dir; a failed `mv` in step 3 restores the `.git` file's original `gitdir:` line before exit 1; steps 4 and 5 never fail the run; the first failing worktree exits 1 and earlier conversions stay.
   - The code repo's local task branches are left in place.
3. `migrations/005-task-clones.sh`: line 2 `# required: yes`, usage `005-task-clones.sh <state-dir>`, within its first five lines. Steps in this order, because a `normal-shell:` handoff reruns only `convert` and `/code-factory:upgrade` then continues from the next migration, so anything after `convert` could be skipped for good:
   - Opt-in detection, then `allow.sh` when opted in: the owner opted in when `<code repo>/.claude/settings.local.json` exists and any `permissions.allow` entry matches `^Bash\(bash .*/scripts/(graph|lock)\.sh \*\)$` (any plugin path). When opted in, run `allow.sh <code repo>` so the `checkout.sh` rule is added, with `--with-run` when an entry also matches `^Bash\(bash .*/scripts/run\.sh \*\)$`. A missing file, unparsable JSON, or no match means not opted in: `allow.sh` is skipped and nothing is printed about it. If `allow.sh` fails, print `cleanup: bash '<allow.sh path>' [--with-run] '<code repo>'` and go on. The code repo is `bash code-repo.sh <state-dir>`.
   - Then run `checkout.sh convert "$1"`, passing its output through. The migration's exit code is always `convert`'s (3 stays 3 so upgrade.md hands off).
   - Idempotent: a second run converts nothing and adds no rule.
4. `templates/REPO.md`: `stateVersion: 5`, and the `worktreeRoot` comment becomes `# task and scratch checkouts (clones), relative to the state dir (gitignored there)`. The field name does not change, so no reader changes.
5. `CHANGELOG.md` `## Unreleased` entry for migration 005 and `convert`.
6. Docs made untrue by this change: the `templates/REPO.md` `worktreeRoot` comment (item 4, which says "task worktrees"). `scripts/migrate-state.sh`'s header mentions task worktrees under `worktrees/` as untouched files; that stays true for migration 001 and is not edited. The prompts' statements about worktrees (`references/common.md`, `commands/manage.md`, `commands/init.md`, agents, `docs/guide.md`) belong to the later prompt ticket and are out of scope here. Existing tests: the search found none in `bot/tests` that depend on `stateVersion`, `state-version.sh`, `allow.sh`, or any migration; tests that pin the old `stateVersion` or `worktreeRoot` comment, if a sibling ticket adds any in `tests/acceptance`, get the new values. The only new test file is `tests/acceptance/test_task_clones_migration.py`, written by acceptance-test.

**Out of scope:** `scratch`, `clean`, `task`, `fetch`, `remove` (other tickets); any prompt, `docs/guide.md`, or `init.md` change; `init-state.sh`; deleting the code repo's local task branches; the code repo's `.claude/worktrees`; any `gh` call or push; changing the `worktreeRoot` field name.

## Diagrams

Crosses components (the migration, `checkout.sh`, `allow.sh`, the code repo, and each checkout). Data flow:

```mermaid
flowchart LR
  Up[/code-factory:upgrade/]
  M[migrations/005-task-clones.sh]
  A[allow.sh]
  C[checkout.sh convert]
  Code[code repo .git]
  Set[(code repo<br/>.claude/settings.local.json)]
  W[legacy worktree under worktreeRoot]
  Up -- "state dir, exit code, output" --> M
  M -- "reads allow rules (opt-in)" --> Set
  M -- "rules, run first" --> A
  A -- "adds checkout.sh rule" --> Set
  M -- "state dir" --> C
  Code -- "tmp clone, origin refs fallback" --> C
  C -- "new .git directory, reset" --> W
  C -- "rm -rf admin dir worktrees/name" --> Code
```

`convert` for one branch worktree is an order-sensitive path (read, act, record):

```mermaid
flowchart TD
  subgraph read
    S[scan root depth 2 for .git files] --> MT{any .git file is a mount point}
    MT -- yes --> NS[print normal-shell, exit 3, change nothing]
    MT -- no --> K[classify: branch, detached, other repo, broken link]
  end
  subgraph act
    K --> T1[tmp clone in worktree .cf-convert.XXXXXX, config, drop origin refs]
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

Tests live in `tests/acceptance/test_task_clones_migration.py` on the fixture, using `Scratch.legacy_worktree`. Each test below fails against an implementation that breaks the rule it names. A case whose outcome depends on starting state asserts that state first (the `.git` file is a file, the stale branch exists in the code repo, and so on).

- [ ] Converting a branch worktree keeps all of the owner's work: a committed change, a commit that exists only on the task branch, a modified tracked file, and an untracked file are all present after `convert`, with the same content, and `git log` of the branch is the same. The worktree path is now a directory-`.git` clone: `git rev-parse --git-common-dir` from it is inside the path, and the code repo's `.git/worktrees/<name>` is gone. Output has one `converted <path> <branch>` line.
- [ ] A converted clone meets the clone contents contract: HEAD is `refs/heads/<branch>`, no local branch exists but `<branch>`, no `refs/remotes/origin/*` names a branch that exists only as a local branch of the code repo (the test creates such a branch and asserts it exists in the code repo first), there is no `objects/info/alternates`, and no upstream is set for the branch. A test fails if the clone keeps the code repo's remote-tracking refs or starts on the code repo's HEAD branch.
- [ ] A converted clone's own `.git/config` carries `code-factory.repo` (the code repo), `code-factory.checkout=task`, `remote.origin.url` equal to the code repo's origin URL (not its path), the full `remote.origin.fetch` refspec, and `user.name`/`user.email` only when the code repo has them. `locate.sh` run inside it prints the factory dir.
- [ ] Origin refs after conversion: with origin reachable, `refs/remotes/origin/*` match origin (including a branch pushed to origin after the worktree was made). With origin made unreachable, `convert` still succeeds, and the clone's `refs/remotes/origin/*` come from the code repo's own `refs/remotes/origin/*`, still omitting local-only branches. Exit 0 in both.
- [ ] A nested worktree (`debug/<id>`) is found and converted. A detached legacy worktree (`legacy_worktree` with branch `None`) is deleted with its admin dir and prints `removed <path>`. A worktree of a different repo prints `skipped <path> (other repo)` and is untouched. A worktree whose gitdir is missing prints `skipped <path> (broken worktree link)` followed by the `cleanup:` line, and is untouched. Multiple legacy worktrees convert in sorted path order.
- [ ] A leftover `.cf-convert.*` dir in a worktree (an interrupted earlier run) is removed before the conversion and none remains afterwards.
- [ ] Mount check: with `CODE_FACTORY_MOUNTINFO` pointing at a table that lists a legacy worktree's `.git` as a mount point (with a space in the path covered as `\040`), `convert` prints `normal-shell:` and the `bash '<checkout.sh>' convert '<FACTORY_DIR>'` command, exits 3, and changes nothing, including worktrees listed earlier in sorted order that are not mount points. With a table that lists no such mount, conversion proceeds. A test fails if the check runs after the first conversion.
- [ ] Failure safety, each its own test. A failure in the tmp clone or config step (for example the code repo made unreadable, or the tmp dir uncreatable) exits 1, leaves the `.git` file and the work tree byte-for-byte as before, leaves no `.cf-convert.*`, and a rerun after the cause is fixed converts it. A failed move of the new `.git` after the old `.git` file is removed restores the `.git` file with its original `gitdir:` line and exits 1. An earlier worktree already converted stays converted when a later one fails, and exit 1 stops at the first failure.
- [ ] A failed removal of the code repo's admin dir (the test makes it fail) does not fail the run: it prints `cleanup: rm -rf '<dir>'` and `converted <path> <branch>` and exits 0. A failed origin fetch is not a failure (see the origin-refs criterion).
- [ ] Idempotent and quiet: a second `convert` run after success, a run with no legacy worktrees, and a run with `<root>` missing print nothing and exit 0. A `convert` run with no `REPO.md` in `<FACTORY_DIR>` exits 2. The code repo's local task branches still exist after conversion.
- [ ] After conversion, `checkout.sh task <PROJECT_DIR> <branch>` at the converted path prints `reused` or `updated` (not exit 5), so the converted checkout is usable by the rest of the factory. `<code repo>/.git/worktrees` does not exist when the test has converted every worktree it made.
- [ ] `migrations/005-task-clones.sh` has `required: yes` within its first five lines, and `state-version.sh` at `stateVersion` 4 lists `005-task-clones.sh required`; at `stateVersion` 5 the REPO.md template reports current. `templates/REPO.md` has `stateVersion: 5` and the new `worktreeRoot` comment, and the field name is unchanged.
- [ ] The migration passes `convert`'s exit code and output through: a run that converts prints the `converted` line and exits 0; a run under the mount-table stub prints `normal-shell:` and exits 3; a `convert` failure exits 1.
- [ ] Opt-in detection, one case each: a `settings.local.json` with a `graph.sh` rule at an old plugin path gains the `checkout.sh` rule (and the other always-allowed rules at the current path) and gets no `run.sh` rule; with an old-path `lock.sh` rule only, likewise; with a `run.sh` rule also present, the `run.sh` rule at the current path is added too (`--with-run`); a file with no graph, lock, or run rule, an unparsable file, and no file are all left byte-for-byte unchanged, with nothing printed about `allow.sh`. A rule whose path does not match the pattern (for example a `graph.sh` rule without the trailing `*`) does not opt in.
- [ ] Ordering and `allow.sh` failure: when `convert` exits 3, the settings file already has the `checkout.sh` rule (the `allow.sh` step ran first). When `allow.sh` fails (the test makes it fail), the migration prints `cleanup: bash '<allow.sh path>' [--with-run] '<code repo>'` (with `--with-run` only when the run rule matched), still runs `convert`, and exits with `convert`'s code. A second full run adds no rule and converts nothing.
- [ ] `convert` and the migration make no `gh` call and no push: a test runs the cases above with the fixture's stub `gh` set to fail on any call and shows none is made.
- [ ] Usage: `convert` with no or a wrong number of arguments exits 2 with a `checkout.sh: `-prefixed message on stderr; stdout carries only the contracted lines, and every warning and error goes to stderr with that prefix.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for migration 005. `bash -n scripts/checkout.sh migrations/005-task-clones.sh` passes, and `commands.lint`, `commands.unit`, and `commands.acceptance` pass. Pre-existing acceptance tests keep their assertions, except any that pins the template's `stateVersion` or the `worktreeRoot` comment, which get the new value.
- [ ] No INVARIANTS.md regressions

## Open questions

none
