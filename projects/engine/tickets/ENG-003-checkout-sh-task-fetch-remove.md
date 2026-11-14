# ENG-003: Add checkout.sh with task, fetch, and remove (clone-based task checkouts)

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M1
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**`: the script never calls `gh pr`); Rules agree across agents (`allow.sh` header and the new `checkout.sh` header state the same exit codes and line formats the later prompt ticket copies)
- **Unverified assumptions**: a local `git clone` of the code repo hardlinks objects when both are on one filesystem and copies when they are not, never failing across mounts; `git fetch <local path> +refs/heads/<b>:refs/heads/<b>` into a clone whose HEAD is another branch updates the ref and leaves the work tree alone; `mv -T` renames a directory atomically within one filesystem and fails when the target exists as a non-empty directory; `git check-ref-format --branch` rejects the names a task branch must not have; `git cherry` marks a commit `-` when an equivalent patch exists upstream (the rebase-cascade case); the tests run on a filesystem where hardlinks and `/proc` are available
- **LOC estimate**: ~250 (`scripts/checkout.sh` new: arg and name validation, REPO.md and code-repo resolution, tmp-dir create with `mv -T`, clone config apply, origin-ref fallback, `task`, `fetch`, `remove`; plus `scripts/allow.sh` one rule and two header edits; business logic only)
- **Depends on**: ENG-001
- **On merge**: none
- **Source**: M1 criteria M1.3 and M1.2 (task checkout create, reuse, remove); design/M1.md sections "`scripts/checkout.sh`", "Checkout names", "Behavior rules" for `task`, `fetch`, `remove`, and "Criteria map" (M1.3)

## Context

A sandboxed session cannot write `<code repo>/.git/worktrees`, so every `git worktree add` an agent runs fails (issue #28). M1 replaces worktrees with standalone clones under `$FACTORY_DIR/<worktreeRoot>/`, created only through one script. This ticket adds `scripts/checkout.sh` with the clone model and the `task`, `fetch`, and `remove` subcommands. `scratch`, `clean`, and `convert` are separate tickets that reuse the helpers written here. The defect it removes is a read-only `.git/worktrees`; what it risks is losing work: the create race and the order of fetch, resolve, and reconcile decide whether a rebased remote branch, a dirty tree, or local-only commits survive a repeat `task` call.

This ticket must start only after ENG-001 is `integrated` (the fixture exists and `commands.acceptance` is set), because acceptance-test writes `tests/acceptance/test_checkout.py` for it.

## Scope

New: `scripts/checkout.sh`. Existing: `scripts/allow.sh`, `scripts/code-repo.sh` (header only), `CHANGELOG.md`. Follow the shape of `scripts/discovery.sh` (usage header, `set -euo pipefail`, REPO.md field read with `sed`) and `scripts/migrate-state.sh` (clone-in-place handling). The behavior is fixed by design/M1.md "Behavior rules" for the three subcommands, "Contracts" for `checkout.sh`, and the tables in this ticket's criteria; read those, they are not repeated here.

1. `scripts/checkout.sh` dispatches `task`, `fetch`, `remove`; any other subcommand, or a wrong argument count, is exit 2 with a usage line on stderr. Its header documents the signature of each subcommand it implements, exit codes 0 to 5, the stdout line formats, and the name rules; the `scratch`, `clean`, and `convert` tickets extend the header and dispatch.
   - Common resolution: `FACTORY_DIR` is `realpath "<PROJECT_DIR>/../.."` and must hold `REPO.md` (exit 2). Root is `$FACTORY_DIR/<worktreeRoot>` (REPO.md frontmatter; missing or `""` means `worktrees`). Code repo is `bash code-repo.sh "$FACTORY_DIR"`. Origin URL is `git -C <code repo> remote get-url origin`; none is exit 1 with `no origin remote in <code repo>`. Base branch is REPO.md `baseBranch`, default `main`, parsed as `discovery.sh` does.
   - Name rules: a task branch passes `git check-ref-format --branch` and does not start with `.tmp-`; the `remove` argument is a task branch name or a scratch name (`^[A-Za-z0-9][A-Za-z0-9._-]*$`); anything else is exit 2, and a name that resolves outside `<root>` is never touched.
   - Helpers the later tickets reuse, written as functions here: the argument and name validation, the tmp dir under `<root>` named `.tmp-<project slug>-<leaf>-XXXXXX` with `mv -T` into place and removal of the tmp dir on any exit path, the clone git config table (`code-factory.repo`, `code-factory.checkout` set to `task` or `scratch`, `remote.origin.url`, full `remote.origin.fetch`, `user.name` and `user.email` each only when the code repo has one), and the origin-ref fallback (fetch the code repo's `+refs/remotes/origin/*:refs/remotes/origin/*` when the origin fetch fails). Only `task` and `fetch` use all of them today; keep them callable without `task`-specific state.
   - Clone method: a local clone of the code repo that leaves no `objects/info/alternates`, holds no local branch but its own, and has `refs/remotes/origin/*` that never mirror the code repo's local branches. How it is made is the implementer's choice (design "Left to tickets"); it must work when the code repo's `.git` and `<root>` are on different mounts.
2. `task`, `fetch`, `remove` as the design's three Behavior-rules tables define them (source order, `<base>` forms, reconcile rows, exit codes 0 to 5, stdout lines). `task`'s `<base>` bare-name fetch uses the same per-branch source and forced update as `fetch`; share that code.
3. `scripts/allow.sh`: add `Bash(bash $scripts/checkout.sh *)` to the always-allowed rules and update the header's "Always allowed" list. The `--with-run` rules are unchanged.
4. `scripts/code-repo.sh` header only: state that a task or scratch checkout (a clone carrying `code-factory.repo`) resolves to the code repo through that key. No code change.
5. `CHANGELOG.md` `## Unreleased` entry for `checkout.sh`.
6. Docs made untrue by this change: the `scripts/allow.sh` header's rule list (item 3). `commands/init.md` Permissions does not enumerate rules and is owned by the prompt ticket. Existing tests: the search found none in `bot/tests` that depend on `allow.sh` or any checkout behavior, so none are affected; the only new test file is `tests/acceptance/test_checkout.py`, written by acceptance-test.

**Out of scope:** `scratch`, `clean`, `convert`; `migrations/005-task-clones.sh`; any prompt, `docs/guide.md`, or `templates/REPO.md` change; `init-state.sh`; deleting the code repo's local task branches; any `gh` call; pushing to origin; `commands.checkoutSetup`.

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
    V[validate args and names] --> F[fetch --prune origin, best effort]
    F --> S[resolve source: checkout, code repo branch, origin branch, new from base]
    S --> B[bare-name base: fetch into refs/heads]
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
    S --> C[print created after mv -T]
  end
```

## Acceptance criteria

Tests live in `tests/acceptance/test_checkout.py` on the ENG-001 fixture (`add_row` is not needed here). Each test below fails against a script that breaks the rule it names. A case whose outcome depends on the starting refs asserts that starting condition first.

- [ ] `task <branch> <base>` for a branch that exists nowhere creates `<root>/<branch>`, prints `created <path> <sha>` with the sha of `<base>`, exits 0, leaves no `.tmp-*` dir under `<root>`, and the checkout has no upstream configured. Both `<base>` forms are covered: `origin/<x>` and a bare task-branch name (the bare name is a branch that exists only in another task checkout).
- [ ] A new task checkout's own `.git/config` carries `code-factory.repo` (the code repo), `code-factory.checkout=task`, `remote.origin.url` equal to the code repo's origin URL (not the code repo's path), the full `remote.origin.fetch` refspec, and `user.name`/`user.email` only when the code repo has them set (one case with, one without). It has no `objects/info/alternates`, no local branch other than its own, and a `refs/remotes/origin/*` set that omits a branch that exists only as a local branch of the code repo.
- [ ] `<code repo>/.git/worktrees` does not exist after `task` (create, reuse, update), `fetch`, and `remove`, and the code repo's refs and config are unchanged by them.
- [ ] Source order: with the branch existing in several sources at once, an existing checkout wins over the code repo's `refs/heads/<branch>`, which wins over `origin/<branch>`, which wins over `<base>`. A case per source checks the resulting HEAD sha. Checking out from source 2 or 3 then reconciles as for a repeat.
- [ ] `task` with no `<base>` for a branch present in no source exits 3 with no directory created; with a `<base>` that resolves nowhere exits 3 before any change (on a create no directory or `.tmp-*` is left; on a repeat the checkout's HEAD, tree, and refs are unchanged, including no reconcile). A test fails if the base is resolved after the clone or the reconcile.
- [ ] Repeat `task` on an existing checkout does not re-clone (an untracked marker file in the tree survives) and prints `reused <path> <sha>` when `origin/<branch>` is absent, equal to local, or an ancestor of local. When the checkout's HEAD is on another branch it checks `<branch>` out on a clean tree and exits 4 on a dirty tree without changing it.
- [ ] Reconcile on a repeat call, each with its own test: local an ancestor of `origin/<branch>` fast-forwards and prints `updated`; diverged where `git cherry origin/<branch> <branch>` has no `+` lines (the remote was rewritten by a rebase carrying the same patches) resets to `origin/<branch>` and prints `updated`; diverged with local-only commits exits 4, states the number of local-only commits on stderr, and leaves the branch, tree, and index untouched. The divergence cases fail if the script force-resets without checking `git cherry`.
- [ ] A move that is needed with a dirty tree exits 4 and touches nothing; no move with a dirty tree prints `reused`, writes `warn: uncommitted changes in <path>` to stderr, and keeps the changes. Untracked-only dirt counts as dirty only if the implementation's move would overwrite it; the test pins whichever the implementation chooses and the report names it.
- [ ] A bare-name `<base>` is fetched into `refs/heads/<name>` (forced) on every `task` call that names it, whether the call creates or reuses the checkout and whatever the branch's source: after the lower task branch is rewritten in its own checkout, a repeat `task` with that base makes `git diff <base>...HEAD` in the stacked checkout use the rewritten lower branch. For a reused checkout, the branch itself is not rebased onto `<base>`.
- [ ] When the origin fetch fails (origin made unreachable), `task` writes a `warn:` line to stderr and still succeeds on the last-fetched refs: a new clone's `refs/remotes/origin/*` come from the code repo's own `refs/remotes/origin/*`, and still omit branches that are local-only in the code repo. Exit 0.
- [ ] A failure partway through a create (a test makes the clone or config step fail, for example an unwritable or colliding target) removes the `.tmp-*` dir, exits 1, and leaves the target path absent. When the target path appears between the tmp build and the final move, the tmp dir is discarded, the existing path is untouched, and the exit is 1. A test fails if the script moves into an existing directory or leaves the tmp dir.
- [ ] `task` at a path that holds a legacy worktree (`<path>/.git` is a file; built with `Scratch.legacy_worktree`) exits 5 and touches nothing; at a path that exists with no `.git` it exits 1 with `not a checkout: <path>` and touches nothing. `remove` of a legacy worktree path exits 5 and leaves it.
- [ ] Names: a branch name that fails `git check-ref-format --branch`, one starting `.tmp-`, and (for `remove`) a name with `..` or a leading `/` or a leading `-` exit 2 and change nothing; a nested branch such as `debug/<id>` creates, reuses, and removes at `<root>/debug/<id>`. Missing `REPO.md` above `<PROJECT_DIR>` is exit 2; a code repo with no origin remote is exit 1 naming the repo.
- [ ] `worktreeRoot` is honored: with REPO.md `worktreeRoot` set to another name, checkouts land under that name; with it missing or `""` they land under `worktrees`.
- [ ] `fetch <checkout> <branch>...` writes a forced `refs/heads/<branch>` in the target for each branch, taking the sha from the task checkout `<root>/<branch>` when it exists and from `origin/<branch>` (after a fetch) otherwise, prints `fetched <branch> <sha>` per branch in argument order, and prints the same sha on a repeat when the source has not moved. A rewritten source branch replaces the stale copy in the target (the test rewrites the lower branch first and shows the target's ref moved). The target's HEAD and work tree do not change.
- [ ] `fetch` exits 2 before any fetch when the target's HEAD is one of the listed branches, and when the target has no `code-factory.checkout` config (a plain dir or a repo that is not under `<root>`); exit 3 when a listed branch resolves nowhere, with the branches before it already fetched and none after it.
- [ ] `remove <name or branch>` deletes an existing task or scratch checkout (build the scratch one by hand, since `scratch` is a later ticket) and prints `removed <path>` even when the tree is dirty and has unpushed commits; an absent one prints `absent <path>` and exits 0 (so a second `remove` is a no-op); a failed `rm` (a test makes the removal fail) exits 1 and the checkout is left. A test fails if `remove` guards on a dirty tree.
- [ ] `locate.sh` run from inside a created task checkout prints the factory dir, and `run.sh <task checkout> 'echo $CF_PROBE'` prints `1` after the test sets REPO.md `commands.shellSetup` to `export CF_PROBE=1`, so the `code-factory.repo` key lets `locate.sh` and `run.sh` work from a clone.
- [ ] Usage: a wrong argument count and an unknown subcommand exit 2 with a `checkout.sh: ` prefixed message on stderr. Stdout carries only the contracted action lines; every warning and error goes to stderr with the `checkout.sh: ` prefix.
- [ ] `scripts/allow.sh` run on a fixture code repo adds a rule for `checkout.sh`, a second run adds none, and its header names `checkout.sh` among the always-allowed scripts. `scripts/code-repo.sh`'s header names a task or scratch checkout as a case it covers; no other line of that script changes.
- [ ] `checkout.sh` makes no `gh` call and no push; a test runs every `task`, `fetch`, `remove` case with the fixture's stub `gh` set to fail on any call and shows none is made.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for `checkout.sh`. `bash -n scripts/checkout.sh scripts/allow.sh` passes, and `commands.lint`, `commands.unit`, and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
