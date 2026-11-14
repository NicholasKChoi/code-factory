# ENG-004: Add scratch and clean to checkout.sh

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M1
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (`scripts/**`: the script never calls `gh pr`); Rules agree across agents (the `checkout.sh` header grows the `scratch` and `clean` signatures, exit codes, and line formats the later prompt ticket copies, and must stay consistent with the part ENG-003 wrote)
- **Unverified assumptions**: `git clone --no-checkout` of the code repo followed by `git fetch --prune origin` leaves `refs/remotes/origin/*` matching origin; `git fetch <task checkout path> +refs/heads/<b>:refs/heads/<b>` into a clone whose HEAD is detached updates the ref; `git checkout --detach <sha>` succeeds for a SHA that is reachable only from a fetched task branch; `git config --get code-factory.project` / `code-factory.checkout` on a checkout's own config returns what the script set, with nothing inherited from the global config; `mv -T` of a directory onto an absent path is atomic within one filesystem; `graph.sh <file> list branch status` reads `ARCHIVE.md` the same as a `TASK-GRAPH.md` (the archive copies the table header)
- **LOC estimate**: ~150 (`scripts/checkout.sh`: `scratch` subcommand over ENG-003's helpers, `clean` scan and keep/remove decision, header and dispatch extension; business logic only)
- **Depends on**: ENG-003
- **On merge**: none
- **Source**: M1 criteria M1.4 (`scratch`) and M1.2 (scratch and clean rows of `test_checkout.py`); design/M1.md sections "`scripts/checkout.sh`", "Checkout names", "Behavior rules" for `scratch` and `clean`, and "Criteria map" (M1.4); plans/M1.md outline C

## Context

Agents that only read or build (review, suite, tech-lead, rebase, babysitter, ticket, debugger, discovery) cannot run `git worktree add` in a sandbox (issue #28). ENG-003 added `scripts/checkout.sh` with clone-based task checkouts; this ticket adds the throwaway kind, `scratch`, and `clean`, which the manager runs at the start of `run`, `drive`, and `babysit` to remove leftovers. What is at stake is that `clean` removes only what is safe: another project's scratch checkouts, a live task's checkout, and a legacy worktree must survive, and a stale scratch must never be reused.

This ticket must start only after ENG-003 is `integrated`: acceptance-test extends `tests/acceptance/test_checkout.py` for every row here, and the helpers it reuses live in ENG-003's `scripts/checkout.sh`.

## Scope

Existing: `scripts/checkout.sh` (as ENG-003 leaves it: `task`, `fetch`, `remove`, with shared helpers for arg and name validation, REPO.md and code-repo resolution, tmp dir under `<root>` named `.tmp-<slug>-<leaf>-XXXXXX` with `mv -T` and removal on any exit path, the clone git config, the origin-ref fallback, and the per-branch forced fetch `fetch` uses), `CHANGELOG.md`. No new file. Read the design's Behavior rules for `scratch` and `clean`; they are not repeated here.

1. `scripts/checkout.sh` dispatch and usage header: add `scratch <PROJECT_DIR> <name> <ref> [<task branch> ...]` and `clean <PROJECT_DIR>`, with their exit codes and stdout line formats (`created <path> <sha>`; `removed <path>` and `kept <path> (<reason>)`). `convert` stays absent (a later ticket). Reuse ENG-003's helpers; do not copy them.
2. `scratch`: as the design's `scratch` table defines it (ordering, `<ref>` forms, exit 3 for an unresolved `<ref>` or listed branch, always a fresh clone, an existing path that is a task checkout (exit 2) or a legacy worktree (exit 5), failure cleanup). The scratch name rule is `^[A-Za-z0-9][A-Za-z0-9._-]*$`. The checkout carries the clone config ENG-003 applies, with `code-factory.checkout=scratch` and `code-factory.project=<project slug>` (the basename of `<PROJECT_DIR>`). Each listed task branch is fetched into the new clone with the same per-branch source and forced update as `fetch` (a task checkout first, else `origin/<branch>`); share that code.
3. `clean`: as the design's `clean` table defines it. It reads the `branch` and `status` of every row of every `<FACTORY_DIR>/projects/*/TASK-GRAPH.md` and `ARCHIVE.md` with `graph.sh <file> list branch status`. It removes with the same removal `remove` uses.
4. Existing docs made untrue: the `checkout.sh` header (ENG-003 documents only `task`, `fetch`, `remove` and says the later subcommands extend it) and `CHANGELOG.md` `## Unreleased` (extend ENG-003's entry or add one for `scratch` and `clean`). No other doc names these subcommands yet; the prompt ticket owns every agent, command, pipeline, and guide statement. Existing tests: a test of ENG-003's usage case that uses `scratch` or `clean` as its example of an unknown subcommand now gets a name that is still unknown; any other existing test keeps its assertions. The implementer lists every test it edits.

**Out of scope:** `convert` and `migrations/005-task-clones.sh`; any prompt, `docs/guide.md`, or `templates/REPO.md` change; changes to `task`, `fetch`, `remove` behavior (only shared-helper extraction needed to reuse them); deleting the code repo's local task branches; any `gh` call; pushing to origin; writing `tests/acceptance/test_checkout.py` rows (acceptance-test does that from the criteria below).

## Diagrams

Crosses components (the script reads the code repo, origin, task checkouts, and every project's graph, and writes under the state dir). Scratch data flow:

```mermaid
flowchart LR
  Origin[(origin)]
  Code[code repo .git<br/>read only]
  T[task checkouts<br/>under root]
  G[projects/*/TASK-GRAPH.md<br/>and ARCHIVE.md]
  S[scratch checkout]
  Code -- "clone, origin refs" --> S
  Origin -- "fetch --prune origin" --> S
  T -- "fetch listed task branches" --> S
  G -- "clean: list branch status" --> C[clean]
  C -- "remove own-project scratch, tmp dirs, retired task checkouts" --> S
```

`clean` decides per entry under `<root>`; read, act, record:

```mermaid
flowchart TD
  subgraph read
    A[scan root depth-first; a dir with .git is a checkout] --> B[read branch and status of every project graph and archive]
  end
  subgraph act
    B --> D{entry kind}
    D -- "scratch, this project" --> RM[remove]
    D -- "scratch, other project" --> SK[untouched, no output]
    D -- ".tmp-this-slug-*" --> RM
    D -- "legacy worktree" --> K1[kept legacy worktree]
    D -- "task, debug/*" --> K2[kept debug branch]
    D -- "task, live row anywhere" --> K3[kept live row]
    D -- "task, only retired rows" --> RM
    D -- "task, no row" --> K4[kept no graph row]
  end
  subgraph record
    RM --> O1[print removed, or kept remove failed]
    K1 & K2 & K3 & K4 --> O2[print kept with reason]
  end
```

## Acceptance criteria

Tests extend `tests/acceptance/test_checkout.py` on the ENG-001 fixture, using `Scratch.add_row` for graph rows and `Scratch.legacy_worktree` for the legacy case. Each test fails against a script that breaks the rule it names. A case whose outcome depends on the starting refs asserts that starting condition first.

- [ ] `scratch <name> <ref>` creates `<root>/<name>` as a detached checkout at `<ref>`, prints `created <path> <sha>` with the sha of `<ref>`, exits 0, and leaves no `.tmp-*` dir. Cases for each `<ref>` form: `origin/<x>`, a listed task branch, and a SHA that is reachable only from a listed task branch (the SHA is absent from origin and from the code repo's `refs/remotes/origin/*`).
- [ ] The scratch checkout's own `.git/config` carries `code-factory.checkout=scratch` and `code-factory.project=<slug of PROJECT_DIR>` and the clone config `task` checkouts get (`code-factory.repo`, `remote.origin.url` equal to the code repo's origin URL, the full `remote.origin.fetch` refspec). It has no `objects/info/alternates`, and a `refs/remotes/origin/*` set that omits a branch that exists only as a local branch of the code repo. A task checkout never carries `code-factory.project`.
- [ ] Each listed task branch is present as `refs/heads/<branch>` in the scratch at the sha of the source: the task checkout `<root>/<branch>` when it exists (with a commit the code repo and origin do not have), else `origin/<branch>`. Branches are fetched in argument order, and a listed branch rewritten in its task checkout since an earlier scratch is picked up by a new scratch. The scratch's HEAD is detached, not on a listed branch.
- [ ] `scratch` is never reused: a second `scratch` with the same name, after a file was added in the first, produces a fresh clone without that file and prints `created`. An interrupted run's leftover at `<root>/<name>` (a plain scratch dir) is replaced. A test fails if the existing dir is kept.
- [ ] `<ref>` that resolves nowhere, and a listed task branch that resolves nowhere (no task checkout, no `origin/<branch>`), each exit 3 and leave no directory at `<root>/<name>` and no `.tmp-*` dir, including when a leftover existed at that path (it was already removed). The listed-branch case fails if the script checks out `<ref>` before fetching the listed branches.
- [ ] `scratch` at a name that is an existing task checkout exits 2 and leaves it intact; at a legacy worktree (`<path>/.git` is a file) exits 5 and leaves it intact. A name that fails the scratch name rule (a leading `.`, `-`, or `/`, a `/` inside, or `..`) exits 2 and changes nothing. A wrong argument count exits 2 with a `checkout.sh: ` prefixed message on stderr.
- [ ] A failure partway through `scratch` (a test makes the clone or the config step fail) removes the `.tmp-*` dir, exits 1, and leaves the target path absent. When the origin fetch fails, `scratch` writes a `warn:` line to stderr and still succeeds on the code repo's own `refs/remotes/origin/*`, which still omit branches that are local-only in the code repo. Exit 0.
- [ ] `scratch` and `clean` write only under `<root>`: `<code repo>/.git/worktrees` does not exist afterwards, and the code repo's refs and config are unchanged. Neither makes a `gh` call or a push (a test sets the fixture's stub `gh` to fail on any call and shows none is made).
- [ ] `clean` removes a scratch checkout tagged with this project (prints `removed <path>`) and leaves one tagged with another project untouched with no output for it. A test builds both by hand-setting `code-factory.project`, and fails if `clean` removes any scratch regardless of the tag.
- [ ] `clean` removes a `.tmp-<this slug>-*` dir and leaves a `.tmp-<other slug>-*` dir. The test picks slugs where one is a prefix of the other, so a match on the bare prefix fails it.
- [ ] `clean` on task checkouts: a branch under `debug/` prints `kept <path> (debug branch)` whatever its graph rows; a branch that is the `branch` cell of a row with any status other than `integrated`, `superseded`, or `discarded` in any project's `TASK-GRAPH.md` prints `kept <path> (live row)`; a branch on no row prints `kept <path> (no graph row)`. A task checkout `debug/<id>` is found two levels below `<root>`, and a dir with a `.git` is not descended into.
- [ ] `clean` removes a task checkout whose branch appears only on retired rows (`integrated`, `superseded`, or `discarded`) in a `TASK-GRAPH.md`, or on any row in a project's `ARCHIVE.md` (built by `graph.sh archive`). When the same branch has a live row in another project's graph, the checkout is kept as `live row`. The test fails if `clean` reads only the calling project's graph, or only `TASK-GRAPH.md` and not `ARCHIVE.md`.
- [ ] `clean` prints `kept <path> (legacy worktree)` for a legacy worktree (built with `Scratch.legacy_worktree`) and does not touch it. When a removal fails (a test makes it fail), `clean` prints `kept <path> (remove failed)`, goes on to the next entry, and exits 0. With nothing to do, or with `<root>` missing, it prints nothing and exits 0.
- [ ] `clean` is idempotent: a second run right after the first prints nothing for the entries the first removed and the same `kept` lines for the rest.
- [ ] Existing `task`, `fetch`, and `remove` behavior is unchanged: pre-existing tests keep their assertions (except an unknown-subcommand case per Scope item 4). The header documents `scratch` and `clean` with exit codes and line formats, and `convert` is not named in it as implemented. `CHANGELOG.md` `## Unreleased` covers them. `bash -n scripts/checkout.sh` passes, and `commands.lint`, `commands.unit`, and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
