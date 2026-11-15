# ENG-003: Add checkout.sh with task, fetch, and remove (clone-based task checkouts)

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M1
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**`: the script never calls `gh pr`); Rules agree across agents (`allow.sh` header and the new `checkout.sh` header state the same exit codes and line formats the later prompt ticket copies); State upgrades are never skipped (the checkout layout moves from worktrees to clones, but migration 005 in ENG-005 owns the upgrade, not this script)
- **Unverified assumptions**: a local `git clone` of the code repo hardlinks objects when both are on one filesystem and copies when they are not, never failing across mounts; `git fetch <local path> +refs/heads/<b>:refs/heads/<b>` into a clone whose HEAD is another branch updates the ref and leaves the work tree alone; `mv -T` renames a directory atomically within one filesystem, fails when the target is a non-empty directory or a file, and silently replaces an empty directory (so the create race needs its own guard); `mktemp -d` accepts a template whose fixed part holds `@` and several `-`; `git check-ref-format --branch` rejects the names a task branch must not have; `git cherry` marks a commit `-` when an equivalent patch exists upstream (the rebase-cascade case); `git fetch --prune origin` exits non-zero when the origin path is gone (the offline test fakes origin that way); `git fetch` into the branch that is the clone's current HEAD is refused without `--update-head-ok` (the basis for `fetch` exit 2 and for the `task` base-equals-branch rule); `git checkout` and `git merge --ff-only` refuse to overwrite an untracked file while `git reset --hard` overwrites it silently (the untracked-file guard for the reset move); `git config --local --get` reads only the clone's own `.git/config`, so a key in the global config never makes a clone look tagged; `rmdir` fails on a non-empty directory and never removes its contents; the tests run on a filesystem where hardlinks are available
- **LOC estimate**: ~320 (`scripts/checkout.sh` new: arg, name, and project-slug validation, REPO.md and code-repo resolution, tmp-dir create with `mv -T`, clone config apply, origin-ref fallback, checkout walk, tag-of-a-clone check, parent cleanup, `task` with the ancestor-checkout refusal, `fetch`, `remove`; plus `scripts/allow.sh` one rule and two header edits; business logic only)
- **Depends on**: ENG-001
- **On merge**: none
- **Source**: M1 criteria M1.3 and M1.2 (task checkout create, reuse, remove); design/M1.md sections "`scripts/checkout.sh`" (Contracts: project slug, tmp dir, path to branch, checkout walk, tag of a clone, edge rules, parent cleanup, exit codes), "Checkout names", "Behavior rules" for `task`, `fetch`, `remove`, "Harness coverage (M1.2)" `test_checkout.py`, and "Criteria map" (M1.3)

## Context

A sandboxed session cannot write `<code repo>/.git/worktrees`, so every `git worktree add` an agent runs fails (issue #28). M1 replaces worktrees with standalone clones under `$FACTORY_DIR/<worktreeRoot>/`, created only through one script. This ticket adds `scripts/checkout.sh` with the clone model and the `task`, `fetch`, and `remove` subcommands, plus the shared helpers (project-slug check, tmp-dir naming, checkout walk, tag of a clone, parent cleanup) that `scratch`, `clean`, and `convert` reuse in later tickets. The defect it removes is a read-only `.git/worktrees`; what it risks is losing work: the create race and the order of fetch, resolve, and reconcile decide whether a rebased remote branch, a dirty tree, or local-only commits survive a repeat `task` call, and the walk and tag rules decide whether `remove` ever deletes a checkout it was not pointed at or a clone the factory did not make.

This ticket must start only after ENG-001 is `integrated` (the fixture exists and `commands.acceptance` is set), because acceptance-test writes `tests/acceptance/test_checkout.py` for it.

## Scope

New: `scripts/checkout.sh`. Existing: `scripts/allow.sh`, `scripts/code-repo.sh` (header only), `CHANGELOG.md`. Follow the shape of `scripts/discovery.sh` (usage header, `set -euo pipefail`, REPO.md field read with `sed`) and `scripts/migrate-state.sh` (clone-in-place handling). The behavior is fixed by design/M1.md "Contracts" for `checkout.sh` (including the project slug, tmp dir, path-to-branch, checkout walk, tag-of-a-clone, and parent-cleanup rules), "Behavior rules" for the three subcommands, and the tables in this ticket's criteria; read those, they are not repeated here.

1. `scripts/checkout.sh` dispatches `task`, `fetch`, `remove`; any other subcommand, or a wrong argument count, is exit 2 with a usage line on stderr. Its header documents the signature of each subcommand it implements, exit codes 0 to 5 with the design's meanings for these three subcommands, the stdout line formats, the name rules, and the project-slug rule; the `scratch`, `clean`, and `convert` tickets extend the header and dispatch.
   - Common resolution: `FACTORY_DIR` is `realpath "<PROJECT_DIR>/../.."` and must hold `REPO.md` (exit 2). (respec 2) Project slug is `basename <PROJECT_DIR>`; an empty slug or one containing `@` is exit 2 (`bad project slug <slug>`) before any change, in every subcommand. Root is `$FACTORY_DIR/<worktreeRoot>` (REPO.md frontmatter; missing or `""` means `worktrees`). (respec 3) The `discovery.sh`-style `sed` read returns `""` as two quote characters and the fixture's line carries a trailing `#` comment, so strip quotes and the comment before testing for empty; a directory named `""` is never created. Code repo is `bash code-repo.sh "$FACTORY_DIR"`. Origin URL is `git -C <code repo> remote get-url origin`; none is exit 1 with `no origin remote in <code repo>`. Base branch is REPO.md `baseBranch`, default `main`, parsed as `discovery.sh` does.
   - Name rules: a task branch passes `git check-ref-format --branch` and does not start with `.tmp-`; the `remove` argument is a task branch name or a scratch name (`^[A-Za-z0-9][A-Za-z0-9._-]*$`); anything else is exit 2, and a name that resolves outside `<root>` is never touched. A `task` whose bare-name `<base>` equals `<branch>` is exit 2 before any change (a branch cannot be its own base, and git refuses a fetch into the checked-out branch).
   - (respec 2) Checkout kinds at a path, from the design's tag-of-a-clone rule: `<path>/.git` a file is a legacy worktree (exit 5 in `task` and `remove`). `<path>/.git` a directory is a clone; it is a task checkout when its own config (`config --local`) has `code-factory.checkout=task`, a scratch checkout when `code-factory.checkout=scratch` and `code-factory.project` is non-empty, and untagged otherwise (key missing, another value, or `scratch` with no project). No subcommand ever removes an untagged clone. A directory with no `.git` is a plain dir.
   - (respec 2) Checkout walk, as a function that starts at any dir (used here by `remove`'s "holds a checkout" test; `clean` and `convert` reuse it): per the design's rule (skip symlinks, skip `.tmp-*` only at `<root>` itself, an entry with a `.git` file or dir is a checkout and is not descended into, any other dir is descended into with no depth limit, entries sorted by name, depth-first).
   - (respec 2) Path to branch: a task checkout's branch is its path relative to `<root>`, never read from its HEAD. `task`, `fetch`'s per-branch source, and `remove` locate a task checkout as `<root>/<branch>`; write the inverse as a helper only if this ticket calls it (`clean` needs it in a later ticket).
   - (respec 2) Ancestor checkout: `task` checks, with the args and before any fetch, every ancestor directory of `<root>/<branch>` strictly below `<root>`; one with a `.git` (file or dir) is exit 2 (`inside checkout <ancestor>`) and nothing is touched (branch `debug/x` while `<root>/debug` is a checkout).
   - (respec 5) Edge rules, per design/M1.md Contracts "Edge rules" and the `task` and `fetch` tables (ENG-004 and ENG-005 reuse them):
     - Non-directory on the task path: when `<root>/<branch>`, or any ancestor of it below `<root>`, is a file or a symlink (to anything), `task` exits 2 naming that path, checked with the args before any fetch or other change, and leaves it intact.
     - Source checkout: wherever a branch is looked up at `<root>/<branch>` as a source (`fetch`'s per-branch source and `task`'s bare-name `<base>` fetch), only a clone tagged `task` counts. Any other kind there (a plain dir, an untagged clone, a scratch checkout, a file, or a symlink) is treated as absent for source lookup, so the lookup falls through to `origin/<branch>`, and the path is left intact. A legacy worktree there is exit 5 naming the path, before any change: `fetch` checks every listed branch with the args, before any fetch, so no branch is fetched; `task` exits 5 with no checkout created and an existing checkout's refs, HEAD, index, and tree unchanged.
     - `<base>` form: a `<base>` that begins `origin/` is always the origin form (`origin/<x>`, resolved after the fetch); anything else, `main` included, is a bare task-branch name and follows the source rule (a task-tagged clone at `<root>/<name>`, else `origin/<name>`, else exit 3). A task branch whose name begins `origin/` therefore cannot be named as a bare-name base.
   - (respec 5) Exit 5 message: every exit 5 (`task`, `fetch`, `remove`) writes a stderr message that names the legacy path and both remedies, `/code-factory:upgrade` and a rerun of `bash '<checkout.sh>' convert '<FACTORY_DIR>'` (with the script's own path and the resolved factory dir), per the design's exit-code table; other wording is the implementer's.
   - Dirty-tree rule (used by every `task` move and by the reuse warning): the tree is dirty when `git status --porcelain --untracked-files=no` prints anything (staged or unstaged changes to tracked files). Untracked files alone never make it dirty. Separately, a move (checkout of `<branch>`, fast-forward, or reset) that would overwrite an untracked file in the tree exits 4 and touches nothing; `reset --hard` does not refuse this on its own, so the script checks before it moves. Untracked files a move would not overwrite neither block the move nor produce the `warn:` line, and they survive it.
   - Create race: the final move into `<path>` must not replace anything that appeared there after the source was resolved, including an empty directory (which `mv -T` replaces). The mechanism (a no-replace rename, or a check immediately before the move) is the implementer's choice. For a nested branch, creating the missing parent dirs of `<path>` is part of the create.
   - Helpers the later tickets reuse, written as functions here: the argument, name, and project-slug validation; (respec 2) the tmp dir made with `mktemp -d "<root>/.tmp-<slug>@<leaf>-XXXXXX"`, always directly under `<root>` whatever the branch's depth, where `<leaf>` is the branch's last `/` segment for a task (a scratch name later), with `mv -T` into place and removal of the tmp dir on any exit path; the clone git config table (`code-factory.repo`, `code-factory.checkout` set to `task` or `scratch`, `remote.origin.url`, full `remote.origin.fetch`, `user.name` and `user.email` each only when the code repo has one; `code-factory.project` is set by `scratch` in a later ticket); the origin-ref fallback (fetch the code repo's `+refs/remotes/origin/*:refs/remotes/origin/*` when the origin fetch fails); the checkout walk and tag-of-a-clone check above; and (respec 2) parent cleanup: after a removal below depth 1, `rmdir` each parent that is now empty, up to but not including `<root>`, silently, ignoring a failed `rmdir`. Keep them callable without `task`-specific state.
   - Clone method: a local clone of the code repo that leaves no `objects/info/alternates`, holds no local branch other than its own and the task branches fetched into it (a bare-name `<base>`, or branches `fetch` adds later), and has `refs/remotes/origin/*` that never mirror the code repo's local branches. How it is made is the implementer's choice (design "Left to tickets"); it must work when the code repo's `.git` and `<root>` are on different mounts.
2. `task`, `fetch`, `remove` as the design's three Behavior-rules tables define them (source order, `<base>` forms, reconcile rows, refusal rows, exit codes 0 to 5, stdout lines), with the rules above. (respec 3) A `<base>` that resolves nowhere is checked before any clone or reconcile and changes no `refs/heads/*`, HEAD, index, or tree; on a create the best-effort `fetch --prune origin` runs only inside the tmp clone (the code repo's refs stay unchanged), and on a repeat it may update the checkout's `refs/remotes/origin/*`. `task`'s `<base>` bare-name fetch uses the same per-branch source and forced update as `fetch`; share that code. (respec 2) `task` at an existing path: a legacy worktree is exit 5, a plain dir is exit 1 (`not a checkout: <path>`), and an untagged clone or a scratch checkout is exit 1 (`not a task checkout: <path>`); each touches nothing. (respec 2) `remove` follows the design's `remove` table: a task or scratch checkout of any project is removed with no dirty or unpushed guard, then parent cleanup; a plain dir in which the walk finds no checkout is removed; a plain dir in which the walk finds a checkout is exit 2 (`<path> holds checkouts`); an untagged clone is exit 2 (`untagged clone <path>`); a legacy worktree is exit 5. The design's `remove` table does not cover a path that exists and is not a directory (a file or symlink); this ticket fills it as the design's `scratch` table does: exit 2, left intact.
3. `scripts/allow.sh`: add `Bash(bash $scripts/checkout.sh *)` to the always-allowed rules and update the header's "Always allowed" list. The `--with-run` rules are unchanged.
4. `scripts/code-repo.sh` header only: state that a task or scratch checkout (a clone carrying `code-factory.repo`) resolves to the code repo through that key. No code change.
5. `CHANGELOG.md` `## Unreleased` entry for `checkout.sh`.
6. Docs made untrue by this change: the `scripts/allow.sh` header's rule list (item 3). `commands/init.md` Permissions does not enumerate rules and is owned by the prompt ticket. Existing tests: the search found none in `bot/tests` that depend on `allow.sh` or any checkout behavior, so none are affected; the only new test file is `tests/acceptance/test_checkout.py`, written by acceptance-test.

**Out of scope:** `scratch`, `clean`, `convert` (and the tmp-dir owner rule `clean` applies, beyond naming tmp dirs so it can); `migrations/005-task-clones.sh`; any prompt, `docs/guide.md`, or `templates/REPO.md` change; `init-state.sh`; deleting the code repo's local task branches; any `gh` call; pushing to origin; `commands.checkoutSetup`.

## Diagrams

Crosses components (the script reads the code repo and origin and writes clones under the state dir). Task checkout data flow for this ticket:

```mermaid
flowchart LR
  Origin[(origin)]
  Code[code repo .git<br/>read only]
  T1[task checkout A]
  T2[task checkout B<br/>stacked on A]
  Code -- "clone, origin refs, refs/heads source" --> T1 & T2
  Origin -- "fetch --prune origin" --> T1 & T2
  T1 -- "fetch A as base (forced)" --> T2
```

`task` is a control path where order decides outcomes; read, act, record:

```mermaid
flowchart TD
  subgraph read
    V[validate args, names, slug] --> G{path or ancestor below root}
    G -- "file or symlink, or ancestor has .git" --> E2[exit 2]
    G -- "legacy worktree at path or at bare-name base source" --> E5[exit 5, names upgrade and convert rerun]
    G -- "ok" --> F[fetch --prune origin, best effort]
    F --> S[resolve source: checkout, code repo branch, origin branch, new from base]
    S --> K{existing path kind}
    K -- "plain dir, untagged clone, scratch" --> E1[exit 1]
    K -- "task checkout, or absent" --> B[bare-name base: fetch into refs/heads from task clone or origin]
  end
  subgraph act
    B --> R{reconcile with origin/branch}
    R -- "absent, equal, ancestor" --> N[no move]
    R -- "local behind, or diverged with no local-only commits" --> M[fast-forward or reset --hard]
    R -- "diverged with local-only commits, or move on dirty tree" --> X[exit 4, nothing touched]
  end
  subgraph record
    N --> P[print reused]
    M --> U[print updated]
    B --> C[print created after mv -T from .tmp-slug@leaf]
  end
```

`remove` decides by the kind at the path:

```mermaid
stateDiagram-v2
  [*] --> Absent: no path
  [*] --> Legacy: .git is a file
  [*] --> Tagged: clone tagged task or scratch
  [*] --> Untagged: clone, no valid tag
  [*] --> PlainEmpty: plain dir, walk finds no checkout
  [*] --> PlainHolds: plain dir, walk finds a checkout
  [*] --> NotDir: file or symlink
  Absent --> [*]: print absent, exit 0
  Legacy --> [*]: exit 5
  Tagged --> Cleanup: rm -rf
  PlainEmpty --> [*]: rm -rf, print removed
  Cleanup --> [*]: rmdir empty parents below root, print removed
  Untagged --> [*]: exit 2
  PlainHolds --> [*]: exit 2
  NotDir --> [*]: exit 2
```

## Acceptance criteria

Tests live in `tests/acceptance/test_checkout.py` on the ENG-001 fixture (`add_row` is not needed here). Each test below fails against a script that breaks the rule it names. A case whose outcome depends on the starting refs asserts that starting condition first.

- [ ] (respec 2) `task <branch> <base>` for a branch that exists nowhere creates `<root>/<branch>`, prints `created <path> <sha>` with the sha of `<base>`, exits 0, leaves no `.tmp-*` dir under `<root>`, and the checkout has no upstream configured. Both `<base>` forms are covered: `origin/<x>` and a bare task-branch name (the bare name is a branch that exists only in another task checkout). A three-segment branch `a/b/c` is created at `<root>/a/b/c`.
- [ ] (respec 2) The in-progress tmp dir is named `.tmp-<slug>@<leaf>-` plus a random suffix, directly under `<root>`, with `<leaf>` the branch's last segment: for a nested branch, a test that observes the create mid-way (for example a `git` wrapper first on `PATH` that records the directories under `<root>` before delegating) finds it there with that prefix; a test fails if the tmp dir is made inside the branch's parent dir or without the `@`. A `PROJECT_DIR` whose basename contains `@` exits 2 with `bad project slug` on stderr for each of `task`, `fetch`, `remove`, and nothing is created or removed.
- [ ] A new task checkout's own `.git/config` carries `code-factory.repo` (the code repo), `code-factory.checkout=task`, `remote.origin.url` equal to the code repo's origin URL (not the code repo's path), the full `remote.origin.fetch` refspec, and `user.name`/`user.email` only when the code repo has them set, and no `code-factory.project`. (respec 4) "Set" means `git -C <code repo> config --get <key>` prints a value, at any scope, so a global value counts. The "without" case removes both keys from the fixture's global gitconfig and from the code repo's local config before the create, then checks the clone's local `.git/config` has neither key. The "with" case checks the clone's local `.git/config` holds the same values the code repo reports. It has no `objects/info/alternates`; (respec 1) its local branches are its own plus the bare-name `<base>` when one was given, and only its own for a create from an `origin/<x>` base; and it has a `refs/remotes/origin/*` set that omits a branch that exists only as a local branch of the code repo.
- [ ] `<code repo>/.git/worktrees` does not exist after `task` (create, reuse, update), `fetch`, and `remove`, and the code repo's refs and config are unchanged by them.
- [ ] Source order: with the branch existing in several sources at once, an existing checkout wins over the code repo's `refs/heads/<branch>`, which wins over `origin/<branch>`, which wins over `<base>`. A case per source checks the resulting HEAD sha. Checking out from source 2 or 3 then reconciles as for a repeat.
- [ ] `task` with no `<base>` for a branch present in no source exits 3 with no directory created; (respec 3) with a `<base>` that resolves nowhere exits 3: on a create no directory and no `.tmp-*` dir is left under `<root>`; on a repeat the checkout's HEAD, working tree, index, and every `refs/heads/*` are unchanged (its `refs/remotes/origin/*` may update from the best-effort fetch), and the branch is not reconciled: a repeat case where `origin/<branch>` is ahead of local asserts the branch stays at its old sha.
- [ ] Repeat `task` on an existing checkout does not re-clone (an untracked marker file in the tree survives) and prints `reused <path> <sha>` when `origin/<branch>` is absent, equal to local, or an ancestor of local. When the checkout's HEAD is on another branch it checks `<branch>` out on a clean tree and exits 4 on a dirty tree without changing it.
- [ ] Reconcile on a repeat call, each with its own test: local an ancestor of `origin/<branch>` fast-forwards and prints `updated`; diverged where `git cherry origin/<branch> <branch>` has no `+` lines (the remote was rewritten by a rebase carrying the same patches) resets to `origin/<branch>` and prints `updated`; diverged with local-only commits exits 4, states the number of local-only commits on stderr, and leaves the branch, tree, and index untouched. The divergence cases fail if the script force-resets without checking `git cherry`.
- [ ] (respec 1) A move that is needed with a dirty tree (a modified or staged tracked file) exits 4 and touches nothing; no move with a dirty tree prints `reused`, writes `warn: uncommitted changes in <path>` to stderr, and keeps the changes. Untracked files: a reset move (the diverged, no-local-only-commits case) and a fast-forward that would each overwrite an untracked file at a path the incoming commit adds exit 4 with the untracked file's content, the branch, and the index unchanged; a test fails if the script runs `reset --hard` without that check. An untracked file the move does not overwrite survives a fast-forward and a reset, and a reuse with only such a file prints `reused` with no `warn:` line.
- [ ] A bare-name `<base>` is fetched into `refs/heads/<name>` (forced) on every `task` call that names it, whether the call creates or reuses the checkout and whatever the branch's source: after the lower task branch is rewritten in its own checkout, a repeat `task` with that base makes `git diff <base>...HEAD` in the stacked checkout use the rewritten lower branch. For a reused checkout, the branch itself is not rebased onto `<base>`.
- [ ] When the origin fetch fails (origin made unreachable), `task` writes a `warn:` line to stderr and still succeeds on the last-fetched refs: a new clone's `refs/remotes/origin/*` come from the code repo's own `refs/remotes/origin/*`, and still omit branches that are local-only in the code repo. Exit 0.
- [ ] A failure partway through a create (a test makes the clone or config step fail, for example an unwritable or colliding target) removes the `.tmp-*` dir, exits 1, and leaves the target path absent. (respec 1) When the target path appears between the tmp build and the final move, as an empty directory, a non-empty directory, or a file (one case each; the test places it with the same `git` wrapper as the tmp-name criterion, creating the path on the first `git` call after the clone), the tmp dir is discarded, the existing path and its contents are untouched, and the exit is 1. A test fails if the script replaces an empty directory at the target, moves into an existing directory, or leaves the tmp dir.
- [ ] (respec 2) `task` refusals at an existing path, each touching nothing (HEAD, tree, config, and contents unchanged): a legacy worktree (`<path>/.git` is a file; built with `Scratch.legacy_worktree`) exits 5; a plain dir with no `.git` exits 1 with `not a checkout: <path>`; a clone with no `code-factory.checkout`, a clone tagged with an unknown value, and a scratch checkout (built by hand) each exit 1 with `not a task checkout: <path>`. A test fails if the script reconciles or checks out a branch in a clone that is not tagged `task`.
- [ ] (respec 2) `task debug/x` while `<root>/debug` is a checkout (a tagged clone, and in a second case a legacy worktree) exits 2 with `inside checkout <root>/debug` on stderr before any fetch: nothing is created under `<root>/debug`, no `.tmp-*` dir is left, and the ancestor checkout's refs, config, and tree are unchanged.
- [ ] Names: a branch name that fails `git check-ref-format --branch`, one starting `.tmp-`, and (for `remove`) a name with `..` or a leading `/` or a leading `-` exit 2 and change nothing; (respec 1) `task <b> <b>` with a bare-name base equal to the branch exits 2 with no directory created and, on an existing checkout, no change to it; a nested branch such as `debug/<id>` creates, reuses, and removes at `<root>/debug/<id>`. Missing `REPO.md` above `<PROJECT_DIR>` is exit 2; a code repo with no origin remote is exit 1 naming the repo.
- [ ] `worktreeRoot` is honored: with REPO.md `worktreeRoot` set to another name, checkouts land under that name; with it missing or `""` they land under `worktrees`, and no directory named `""` is created. (respec 3) At least one case keeps a trailing `#` comment on the `worktreeRoot` line.
- [ ] `fetch <checkout> <branch>...` writes a forced `refs/heads/<branch>` in the target for each branch, taking the sha from the task checkout `<root>/<branch>` when it exists and from `origin/<branch>` (after a fetch) otherwise, prints `fetched <branch> <sha>` per branch in argument order, and prints the same sha on a repeat when the source has not moved. A rewritten source branch replaces the stale copy in the target (the test rewrites the lower branch first and shows the target's ref moved). The target's HEAD and work tree do not change.
- [ ] `fetch` exits 2 before any fetch when the target's HEAD is one of the listed branches, and when the target has no `code-factory.checkout` config (a plain dir or a repo that is not under `<root>`); exit 3 when a listed branch resolves nowhere, with the branches before it already fetched and none after it.
- [ ] (respec 2) `remove <name or branch>` deletes an existing task checkout and a scratch checkout tagged with another project's slug (build the scratch one by hand, since `scratch` is a later ticket) and prints `removed <path>` even when the tree is dirty and has unpushed commits; an absent one prints `absent <path>` and exits 0 (so a second `remove` is a no-op); a failed `rm` (a test makes the removal fail) exits 1 and the checkout is left. A test fails if `remove` guards on a dirty tree.
- [ ] (respec 2) Parent cleanup: `remove a/b/c` when `<root>/a/b/c` is the only checkout under `<root>/a` leaves no `<root>/a`, and `<root>` itself survives even when it ends up empty; when `<root>/a/x` is another checkout, `remove a/b/c` removes `<root>/a/b` and keeps `<root>/a` and `<root>/a/x` unchanged. A test fails if parent cleanup removes a non-empty parent or `<root>`.
- [ ] (respec 2) `remove` refusals, each exit 2 with the path and its contents left intact: a plain dir holding a checkout at any depth (`remove debug` while `<root>/debug/<id>` is a task checkout, and a case where the only checkout is three levels down) states `<path> holds checkouts` on stderr; a clone with no valid tag (no `code-factory.checkout`, an unknown value, and `scratch` with no `code-factory.project`, one case each) states `untagged clone <path>`; a file at the path. `remove` of a plain dir in which the walk finds no checkout (empty, or holding only files) deletes it and prints `removed <path>`. `remove` of a legacy worktree path exits 5 and leaves it. A test fails if the walk stops at a fixed depth or follows a symlink: a plain dir whose only checkout is reached through a symlink is removed without deleting the symlink's target.
- [ ] `locate.sh` run from inside a created task checkout prints the factory dir, and `run.sh <task checkout> 'echo $CF_PROBE'` prints `1` after the test sets REPO.md `commands.shellSetup` to `export CF_PROBE=1`, so the `code-factory.repo` key lets `locate.sh` and `run.sh` work from a clone.
- [ ] Usage: a wrong argument count and an unknown subcommand exit 2 with a `checkout.sh: ` prefixed message on stderr. Stdout carries only the contracted action lines; every warning and error goes to stderr with the `checkout.sh: ` prefix.
- [ ] `scripts/allow.sh` run on a fixture code repo adds a rule for `checkout.sh`, a second run adds none, and its header names `checkout.sh` among the always-allowed scripts. `scripts/code-repo.sh`'s header names a task or scratch checkout as a case it covers; no other line of that script changes.
- [ ] (respec 1) `checkout.sh` makes no `gh` call and no push: (respec 3) the test replaces `Scratch.root/bin/gh` (the `gh` first on PATH in the fixture env, the stub `stub_gh` rewrites) with a stub that appends each invocation to a log file, runs every `task`, `fetch`, `remove` case, and asserts the log is absent or empty after each; it also asserts origin's refs are unchanged after every case. A test fails if the script calls `gh` and ignores its exit.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for `checkout.sh`. (respec 3) `commands.lint`, `commands.unit`, and `commands.acceptance` pass.
- [ ] (respec 5) `task <branch>` where `<root>/<branch>` is a file, and in a second case a symlink to a task checkout, exits 2 naming the path; the file's content and the symlink and its target are unchanged and no `.tmp-*` dir is left. A test fails if the script follows the symlink and reuses the checkout behind it. The same holds for an ancestor below `<root>`: `task a/b` where `<root>/a` is a file, and in a second case a symlink to a directory, exits 2 naming `<root>/a`, before any fetch, with nothing created through the symlink in its target and no `.tmp-*` dir left; a test fails if the script creates `<root>/a/b` by following the symlink.
- [ ] (respec 5) Source checkout kinds, for `fetch` and for a bare-name `<base>`: with `<root>/<b>` a plain dir, an untagged clone, a scratch checkout, a file, or a symlink to a task checkout (one case each) and `origin/<b>` present, `fetch <checkout> <b>` writes the origin sha and `task <x> <b>` fetches the origin sha into `refs/heads/<b>`; with `origin/<b>` absent each exits 3; the path at `<root>/<b>` is unchanged. A test fails if a non-task clone's (or a symlinked checkout's) branch sha is taken as the source.
- [ ] (respec 5) Legacy worktree as a source, exit 5 before any change: with `<root>/<b>` a legacy worktree, `fetch <checkout> <a> <b> <c>` (each of `<a>` and `<c>` resolvable) exits 5 naming the path and the target's refs are all unchanged, `<a>` included; a test fails if `fetch` fetches the branches listed before the legacy one. `task <x> <b>` exits 5 with no checkout and no `.tmp-*` dir created, and on a repeat `task` for an existing task checkout `<x>` with base `<b>` the checkout's refs, HEAD, index, and tree are unchanged.
- [ ] (respec 5) Exit 5 message: in each exit 5 case above and in the `task` and `remove` legacy-worktree-at-path cases, stderr names `/code-factory:upgrade` and `bash '<checkout.sh>' convert '<FACTORY_DIR>'` with the script's path and the fixture's factory dir filled in. A test fails if either remedy is missing.
- [ ] (respec 5) `task <x> main` with no task checkout at `<root>/main` treats `main` as a bare-name base: it fetches `origin/main`'s sha into `refs/heads/main` and creates `<x>` from it; with `<root>/main` a task-tagged clone holding a commit origin lacks, `refs/heads/main` and the new branch take that clone's sha.
- [ ] (respec 3) `<base>` form: `task <x> origin/<y>` where a task checkout `<root>/origin/<y>` exists and origin has no branch `<y>` exits 3 with no directory created; a test fails if a base beginning `origin/` is looked up as a task branch.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-14

- Underspecified: the clone-contents branch rule contradicted the bare-name base fetch; the create race ignored that `mv -T` replaces an empty directory; the untracked-file dirty rule was left to the implementer; the no-`gh` check relied on a failing stub a script could ignore; `remove` of a non-checkout parent dir (`debug`) would `rm -rf` its children.
- Changed: Scope states the dirty-tree, checkout-test, create-race, base-equals-branch, and `remove` non-checkout rules; criteria tagged `(respec 1)` cover them; Unverified assumptions drop `/proc` and add the offline fetch, fetch-into-HEAD, `mv -T` empty-dir, and untracked-overwrite behaviors.
- No branch work exists yet (ENG-003 not started), so nothing is invalidated.

## Re-spec 2 - 2026-11-14

- Underspecified: the design was revised, and the ticket still named tmp dirs `.tmp-<slug>-<leaf>-XXXXXX`, had no project-slug check, judged a checkout by any `code-factory.checkout` value, refused every non-checkout path in `remove` with exit 2, and had no ancestor-checkout, untagged-clone, scratch-at-task-path, walk, or parent-cleanup rule.
- Changed: Scope adds the slug rule (exit 2), the `.tmp-<slug>@<leaf>-XXXXXX` tmp dir directly under `<root>`, the tag-of-a-clone rule, path-to-branch, the unbounded checkout walk, parent cleanup, and the design's new `task` and `remove` refusal rows (a plain dir with no checkout under it is now removed, replacing respec 1's exit 2); criteria tagged `(respec 2)` cover them, and the `remove` diagram is new.
- No branch work exists yet, so nothing is invalidated.

## Re-spec 3 - 2026-11-14

- Underspecified: the unresolved-base criterion demanded an order a create cannot meet; the lint check and the `gh` stub path could pass vacuously; the design is silent on a file or symlink at the task path, a non-task kind at a source path, and how a `<base>` beginning `origin/` is read.
- Changed: Scope states the three filled rules (exit 2 for a non-directory task path, only a `task`-tagged clone is a source with a legacy worktree exit 5, `origin/` prefix is the origin form) plus the `worktreeRoot` quote and comment strip; criteria tagged `(respec 3)` state outcomes, use `commands.lint` and `Scratch.root/bin/gh`, and cover the new rules and the race test hook.
- No branch work exists yet, so nothing is invalidated.

## Re-spec 4 - 2026-11-14

- Underspecified: the clone `user.name`/`user.email` criterion did not say which git config scope counts as "the code repo has them set", and the fixture's global config always sets both.
- Changed: the clone-config criterion defines "set" as `git -C <code repo> config --get <key>` at any scope, with the "without" and "with" cases spelled out; Invariants now names "State upgrades are never skipped" as adjacent.
- No branch work exists yet, so nothing is invalidated.

## Re-spec 5 - 2026-11-14

- Underspecified: design/M1.md now states the edge rules in Contracts; the ticket's filled-in versions missed a file or symlink ancestor of the task path, let `fetch` fetch branches before a legacy-worktree source, and gave no exit 5 message content.
- Changed: Scope cites the design's Edge rules, adds the ancestor file/symlink exit 2, makes a legacy-worktree source exit 5 before any change (all `fetch` branches checked with the args), names `main` as a bare-name base, and requires the exit 5 message to name `/code-factory:upgrade` and a `checkout.sh convert` rerun; `(respec 5)` criteria cover each, and the `task` diagram checks these with the args.
- No branch work exists yet, so nothing is invalidated.

## Rework 1 - 2026-11-14 (review)

Bounced by review at tip d4af8245c50d5094c725b5c867889ada39e6ee00 (report reports/ENG-003-review-1.md). No earlier gate had passed it.

Findings:
- `scripts/checkout.sh:250`: the untracked-file check skips directories. A `task` reset deletes untracked files in a directory that sits where the incoming commit adds a file (untracked `foo/x`, origin rebased onto a commit adding file `foo`: repeat `task` exits 0 `updated` and `foo/x` is gone; the fast-forward version exits 1 instead of 4).
- `scripts/checkout.sh:439-457`: `remove eng-a/sub`, where `eng-a` is a task checkout, `rm -rf`s `sub/` of that checkout's work tree and exits 0.
- `scripts/checkout.sh:41`, `:165-166`, `:173`: errors outside the `git_q`-wrapped git calls reach stderr without the `checkout.sh: ` prefix, or with no message (unwritable `<root>`: `task` exits 1 with only a raw `mktemp` line).

Required fixes:
- [x] When a path the move adds is a directory on disk, count it as an untracked hit if `git ls-files --others -- ":(literal)<path>"` prints anything; reset and fast-forward then both exit 4 with nothing changed.
- [x] `remove` of a path inside a checkout exits 2 with `inside checkout <ancestor>`, via one helper shared with `check_task_target` (lines 333-338).
- [x] The ERR trap prints a `checkout.sh: `-prefixed line, and `mkdir -p` and `mktemp -d` stderr is silenced or prefixed, so every failure carries the prefix.
- [x] Cover each fix in your verification cases (mutation-check), and re-run lint, unit and `python3 -m unittest discover -s tests/acceptance`.

## Rework 2 - 2026-11-14 (review)

Bounced by review at tip 9440f9b3365345a4808c4e5ece4d131b7aab708c (report reports/ENG-003-review-2.md, which gives the exact code for each site and three verification cases). Rework 1's three fixes landed and hold.

Findings:
- `scripts/checkout.sh:292`: `git cherry ... | grep -c '^+' || true` yields 0 when cherry fails, so a diverged checkout's local-only commits are reset away (exit 0 `updated`). `is_dirty` treats a failed `git status` as clean, so an edited tracked file is silently reverted. The untracked-file check ignores the exit status of `git diff` (`:273`) and `git ls-files --others` (`:269`, `:253`). Each check that guards `reset --hard` or the fast-forward must treat a failing git call as an error, not "nothing to lose".

Required fixes:
- [x] Each of those checks stops with `die 1` (prefixed message) when its git call fails; apply the report's code at `:292`, `:253`, `:269`, `:273` and in `is_dirty`.
- [x] Add the report's three verification cases (git wrapper first on PATH failing cherry, status, and diff/ls-files): before the fix the checkout is reset, after it exits 1 with nothing lost. Mutation-check each.
- [x] Re-run lint, unit and `python3 -m unittest discover -s tests/acceptance`.

## Rework 3 - 2026-11-14 (review)

Bounced by review at tip e0b5570760547bd7f46d1b4ce49d07b8d05c7229 (report reports/ENG-003-review-3.md, which has the exact replacement lines and verification case). Rework 2's fixes landed and hold; review 3 checked every other read before a destructive step and found only this one.

Findings:
- `scripts/checkout.sh:143-144` and `:476`: `walk_checkouts` never checks whether `find` failed. With a checkout at `p/sub/eng-1`, `p/notes.txt`, and `p/sub` at mode 000 or 300, `remove p` deletes `notes.txt`, prints a raw `find:` line and exits 1; the ticket requires exit 2 with the path and everything in it kept.

Required fixes:
- [x] In the walk, read the listing with `mapfile -d '' -t entries < <(find "$dir" -mindepth 1 -maxdepth 1 -print0 2>/dev/null | LC_ALL=C sort -z); wait $! || die 1 "cannot list $dir"`.
- [x] At `:476`, use `found=$(walk_checkouts "$path") || exit 1; [[ -z $found ]] || die 2 "$path holds checkouts"` and add `found` to the `local` line.
- [x] Add the report's verification case (unreadable subdirectory: exit 1, prefixed `cannot list` only, nothing deleted) and mutation-check it; re-run lint, unit and `python3 -m unittest discover -s tests/acceptance`.
