# ENG-004: Add scratch and clean to checkout.sh

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M1
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**`: the script never calls `gh pr`); Rules agree across agents (the `checkout.sh` header grows the `scratch` and `clean` signatures, exit codes, line formats, and the closed `clean` reason list the later prompt ticket copies, and must stay consistent with the part ENG-003 wrote)
- **Unverified assumptions**: `git clone --no-checkout` of the code repo followed by `git fetch --prune origin` leaves `refs/remotes/origin/*` matching origin; `git fetch <task checkout path> +refs/heads/<b>:refs/heads/<b>` into a clone whose HEAD is detached updates the ref; `git checkout --detach <sha>` succeeds for a SHA that is reachable only from a fetched task branch; `git config --local --get code-factory.project` / `code-factory.checkout` on a checkout returns what the script set and nothing from the global config; `mv -T` of a directory onto an absent path is atomic within one filesystem; `graph.sh <file> list branch status` reads `ARCHIVE.md` the same as a `TASK-GRAPH.md` (the archive copies the table header) and prints an empty field for an empty `branch` cell; `mktemp -d` accepts a template whose fixed part contains `@`
- **LOC estimate**: ~200 (`scripts/checkout.sh`: `scratch` subcommand and its existing-path rules over ENG-003's helpers, `clean` row read, tmp-owner match, walk-driven judging, header and dispatch extension; business logic only)
- **Depends on**: ENG-003
- **On merge**: none
- **Source**: M1 criteria M1.4 (`scratch`) and M1.2 (scratch and clean rows of `test_checkout.py`); design/M1.md sections "`scripts/checkout.sh`" (tmp dir owner rule, path to branch, checkout walk, tag of a clone, parent cleanup), "Checkout names", "Behavior rules" for `scratch` and `clean`, "Harness coverage" (`test_checkout.py` row), and "Criteria map" (M1.4); plans/M1.md outline C

## Context

Agents that only read or build (review, suite, tech-lead, rebase, babysitter, ticket, debugger, discovery) cannot run `git worktree add` in a sandbox (issue #28). ENG-003 adds `scripts/checkout.sh` with clone-based task checkouts; this ticket adds the throwaway kind, `scratch`, and `clean`, which the manager runs at the start of `run`, `drive`, and `babysit` to remove leftovers. What is at stake is that both delete only what is safe: another project's scratch checkouts and tmp dirs, a live task's checkout, an untagged clone, a legacy worktree, and task checkouts nested under a plain dir must survive, and a stale scratch must never be reused.

This ticket must start only after ENG-003 is `integrated`: acceptance-test extends `tests/acceptance/test_checkout.py` for every row here, and the helpers it reuses live in ENG-003's `scripts/checkout.sh`.

## Scope

Existing: `scripts/checkout.sh` as ENG-003 leaves it per the design's Contracts: `task`, `fetch`, `remove`, with shared helpers for arg, name, and project-slug validation (a slug that is empty or contains `@` is exit 2), REPO.md and code-repo resolution, the tmp dir `mktemp -d "<root>/.tmp-<slug>@<leaf>-XXXXXX"` with `mv -T` and removal on any exit path, the clone git config, the origin-ref fallback, the per-branch forced fetch `fetch` uses, the checkout walk, the tag read of a clone, and parent cleanup. Also `CHANGELOG.md`. No new file. Read the design's Contracts for `checkout.sh` and Behavior rules for `scratch` and `clean`; they are not repeated here. The design fixes the ordering of both subcommands; that ordering is what the order-sensitive criteria below test.

1. `scripts/checkout.sh` dispatch and usage header: add `scratch <PROJECT_DIR> <name> <ref> [<task branch> ...]` and `clean <PROJECT_DIR>`, with their exit codes and stdout line formats (`created <path> <sha>`; `removed <path>` and `kept <path> (<reason>)` with the design's closed reason list: `live row`, `debug branch`, `no graph row`, `legacy worktree`, `no checkout tag`, `remove failed`). `convert` stays absent (a later ticket). Reuse ENG-003's helpers; do not copy them. Where a helper this ticket needs (the walk, the tag read, parent cleanup, the slug check) exists in ENG-003's script only inline, factor it into a shared function in place without changing `task`, `fetch`, or `remove` behavior.
2. `scratch`: as the design's `scratch` table defines it: ordering, `<ref>` forms, exit 3 for an unresolved `<ref>` or listed branch, always a fresh clone, failure cleanup, and every existing-path row (own-project scratch and a plain dir in which the checkout walk finds no checkout are removed and replaced; a plain dir holding any checkout exits 2 with `<path> holds checkouts`; a task checkout, an untagged clone, or another project's scratch exits 2; a legacy worktree exits 5; a file or symlink exits 2; all of these refusals happen before any change). The tmp dir is `<root>/.tmp-<slug>@<name>-XXXXXX`. The scratch name rule is `^[A-Za-z0-9][A-Za-z0-9._-]*$`. The checkout carries the clone config ENG-003 applies, with `code-factory.checkout=scratch` and `code-factory.project=<slug>` (the basename of `<PROJECT_DIR>`). Each listed task branch is fetched into the new clone with the same per-branch source and forced update as `fetch`, per the design's Contracts "Edge rules" branch-source rule: the source is `<root>/<branch>` only when that is a clone tagged `task`; a scratch clone, an untagged clone, a plain dir, a file, or a symlink there counts as absent and the source falls through to `origin/<branch>`; share that code. A legacy worktree at `<root>/<branch>` for any listed branch exits 5, checked for every listed branch with the args, before any change, so before a leftover at `<root>/<name>` is judged or removed.
3. `clean`: as the design's `clean` table defines it, in its three ordered steps. (1) Rows: read the `branch` and `status` of every row of every `<FACTORY_DIR>/projects/*/TASK-GRAPH.md` and `projects/*/ARCHIVE.md` with `graph.sh <file> list branch status`, skipping any row whose `branch` cell is empty. `graph.sh list` prints the row id first, then the named columns, tab-separated, and an empty cell prints as an empty field; the parse must keep empty fields in place (a `read` with a tab `IFS` collapses consecutive tabs and shifts `status` into the branch field). An archive row counts as retired whatever its `status`; the live-row rule reads `status` from `TASK-GRAPH.md` rows only. Step 1 finishes reading every file before anything is removed: when `graph.sh` fails on any file (no `| id |` header, unreadable), the set of live branches is incomplete, so `clean` writes a `checkout.sh: ` prefixed message naming the file to stderr, exits 1, and removes nothing, tmp dirs included. (2) Tmp dirs: each `.tmp-*` entry directly under `<root>`, judged by name only with the design's owner rule (slug is the text between `.tmp-` and the first `@`; no `@` means no owner and the entry is never touched). (3) The checkout walk over `<root>` (unbounded depth, symlinks skipped, a dir with `.git` not descended into); each checkout is judged by the first matching row of the design table in table order, with a task checkout's branch taken from its path under `<root>`, never its HEAD. An untagged clone (per the design's tag rule) is `kept (no checkout tag)` and never removed. Removals use the same removal and parent cleanup `remove` uses. Plain dirs the walk passes through are never printed or removed themselves.
4. Existing docs made untrue: the `checkout.sh` header (ENG-003 documents only `task`, `fetch`, `remove` and says the later subcommands extend it) and `CHANGELOG.md` `## Unreleased` (extend ENG-003's entry or add one for `scratch` and `clean`). No other doc names these subcommands yet; the prompt ticket owns every agent, command, pipeline, and guide statement. Existing tests: a test of ENG-003's usage case that uses `scratch` or `clean` as its example of an unknown subcommand now gets a name that is still unknown; any other existing test keeps its assertions. The implementer lists every test it edits.

**Out of scope:** `convert` and `migrations/005-task-clones.sh`; any prompt, `docs/guide.md`, or `templates/REPO.md` change; changes to `task`, `fetch`, `remove` behavior (only shared-helper extraction needed to reuse them); deleting the code repo's local task branches; any `gh` call; pushing to origin; adding a second project to the fixture; writing `tests/acceptance/test_checkout.py` rows (acceptance-test does that from the criteria below).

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
  T -- "fetch listed task branches (task-tagged clones only; else origin)" --> S
  G -- "clean: list branch status" --> C[clean]
  C -- "remove own-project scratch, own tmp dirs, retired task checkouts" --> S
```

`clean` is an order-dependent decision path; read, act, record:

```mermaid
flowchart TD
  subgraph read
    A[rows: branch and status of every project graph and archive, empty branch skipped]
    A -- "graph.sh fails on any file" --> F[exit 1, nothing removed]
    A --> TM[tmp dirs directly under root, by name]
    TM --> W[checkout walk over root, unbounded depth, sorted]
  end
  subgraph act
    TM --> TO{text between .tmp- and first @}
    TO -- "this slug" --> RM[remove]
    TO -- "other slug, or no @" --> SK[untouched, no output]
    W --> D{first matching row}
    D -- "legacy worktree" --> K1[kept legacy worktree]
    D -- "untagged clone" --> K5[kept no checkout tag]
    D -- "scratch, this project" --> RM
    D -- "scratch, other project" --> SK
    D -- "task, path branch under debug/" --> K2[kept debug branch]
    D -- "task, live row in any graph" --> K3[kept live row]
    D -- "task, only retired or archived rows" --> RM
    D -- "task, no row" --> K4[kept no graph row]
  end
  subgraph record
    RM --> PC[parent cleanup] --> O1[print removed, or kept remove failed]
    K1 & K2 & K3 & K4 & K5 --> O2[print kept with reason]
  end
```

## Acceptance criteria

Tests extend `tests/acceptance/test_checkout.py` on the ENG-001 fixture, using `Scratch.add_row` for the fixture project's graph rows and `Scratch.legacy_worktree` for the legacy case. The fixture has one project; a case that needs another project builds `<factory>/projects/<slug>/TASK-GRAPH.md` by hand in the test (a copy of `templates/TASK-GRAPH.md`), and an archive with `graph.sh archive`. Each test fails against a script that breaks the rule it names. A case whose outcome depends on the starting refs or tree asserts that starting condition first.

- [ ] `scratch <name> <ref>` creates `<root>/<name>` as a detached checkout at `<ref>`, prints `created <path> <sha>` with the sha of `<ref>`, exits 0, and leaves no `.tmp-*` dir. Cases for each `<ref>` form: `origin/<x>`, a listed task branch, and a SHA that is reachable only from a listed task branch (the SHA is absent from origin and from the code repo's `refs/remotes/origin/*`).
- [ ] The scratch checkout's own `.git/config` carries `code-factory.checkout=scratch` and `code-factory.project=<slug of PROJECT_DIR>` and the clone config `task` checkouts get (`code-factory.repo`, `remote.origin.url` equal to the code repo's origin URL, the full `remote.origin.fetch` refspec). It has no `objects/info/alternates`, and a `refs/remotes/origin/*` set that omits a branch that exists only as a local branch of the code repo. A task checkout never carries `code-factory.project`.
- [ ] (respec 3) Each listed task branch is present as `refs/heads/<branch>` in the scratch at the sha of the source: the task checkout `<root>/<branch>` when it is a clone tagged `task` (with a commit the code repo and origin do not have), else `origin/<branch>`. (respec 2) A listed branch rewritten in its task checkout since an earlier scratch is picked up by a new scratch. The scratch's HEAD is detached, not on a listed branch.
- [ ] (respec 3) A listed task branch whose `<root>/<branch>` is not a clone tagged `task` takes its source from `origin/<branch>`: one case each for a scratch clone, an untagged clone, a plain dir, a file, and a symlink at that path, where the path holds a sha that differs from `origin/<branch>` when it can hold one. `scratch` exits 0, the branch's `refs/heads/<branch>` in the new scratch is at `origin/<branch>`, and the thing at `<root>/<branch>` is left intact. When `origin/<branch>` does not exist either, `scratch` exits 3 per the not-found criterion. A test fails if any of these kinds is used as the source or refused with exit 2.
- [ ] (respec 3) A legacy worktree (built with `Scratch.legacy_worktree`) at `<root>/<branch>` for a listed task branch exits 5 before any change, with the exit-5 stderr message the design's exit code table defines: no `.tmp-*` dir is made, the legacy worktree is untouched, and an own-project scratch leftover at `<root>/<name>` (which `scratch` would otherwise remove and replace) is still present with its contents. The check covers every listed branch, not only the first: a case lists a valid branch first and the legacy one second. A test fails if the leftover is removed or the check runs after the clone.
- [ ] `scratch` is never reused: a second `scratch` with the same name, after a file was added in the first, produces a fresh clone without that file and prints `created`. (respec 1) An interrupted run's leftover at `<root>/<name>` is replaced in two cases: a plain dir with no checkout anywhere below it (holding stray files), and a scratch clone tagged with this project. A test fails if either leftover is kept.
- [ ] (respec 1) `scratch` refuses, before any change, an existing `<root>/<name>` it does not own, leaving it and everything under it intact: a plain dir under which the checkout walk finds a checkout (scratch name `debug` while a task checkout `debug/<id>` exists; and a checkout nested more than one level below the plain dir) exits 2 with a message saying the path holds checkouts; a task checkout, an untagged clone (no `code-factory.checkout`, an unknown value, or `scratch` with no `code-factory.project`), a scratch tagged with another project, and a file or symlink at the path each exit 2; a legacy worktree (`<path>/.git` is a file) exits 5. A test fails if any of these is removed.
- [ ] `<ref>` that resolves nowhere, and a listed task branch that resolves nowhere (no task checkout, no `origin/<branch>`), each exit 3 and leave no directory at `<root>/<name>` and no `.tmp-*` dir, including when a removable leftover existed at that path (it was already removed). The listed-branch case fails if the script resolves or checks out `<ref>` before fetching the listed branches (a `<ref>` that is a SHA reachable only from a listed branch must succeed).
- [ ] (respec 1) Names and slugs: a scratch name that fails the name rule (a leading `.`, `-`, or `/`, a `/` inside, or `..`) exits 2 and changes nothing. A `PROJECT_DIR` whose basename contains `@` exits 2 for `scratch` and for `clean` and changes nothing under `<root>`. A wrong argument count for either subcommand exits 2 with a `checkout.sh: ` prefixed message on stderr.
- [ ] (respec 1) A failure partway through `scratch` (a test makes the clone or the config step fail) removes its tmp dir, exits 1, and leaves the target path absent. While it runs, the tmp dir is directly under `<root>` and its name starts with `.tmp-<slug>@`. When the origin fetch fails, `scratch` writes a `warn:` line to stderr and still succeeds on the code repo's own `refs/remotes/origin/*`, which still omit branches that are local-only in the code repo. Exit 0.
- [ ] (respec 2) `scratch` and `clean` write only under `<root>`: the code repo's refs and config are unchanged. In a case that builds no legacy worktree, `<code repo>/.git/worktrees` does not exist afterwards; in a case that builds one with `Scratch.legacy_worktree`, that worktree's admin dir under `<code repo>/.git/worktrees` is unchanged and no other entry appears there. Neither makes a `gh` call or a push: the test replaces the fixture's stub `gh` with one that appends each invocation to a log file, runs the cases, and asserts the log is absent or empty; origin's refs are unchanged.
- [ ] `clean` removes a scratch checkout tagged with this project (prints `removed <path>`) and leaves one tagged with another project untouched with no output for it. A test builds both by hand-setting `code-factory.project` (the other slug's project dir is hand-built), and fails if `clean` removes any scratch regardless of the tag.
- [ ] (respec 1) `clean` applies the tmp owner rule by name: with projects `eng` and `eng-x` (one slug a prefix of the other) and hand-made dirs `.tmp-eng@x-review-AbC123` and `.tmp-eng-x@review-AbC123`, `eng`'s `clean` removes the first (printing `removed`) and leaves the second with no output, and `eng-x`'s `clean` does the reverse. A `.tmp-*` dir with no `@` is left by both with no output. The tmp dirs are judged without reading any git config inside them (an empty tmp dir of this slug is removed).
- [ ] `clean` on task checkouts: a branch under `debug/` prints `kept <path> (debug branch)` whatever its graph rows; a branch that is the `branch` cell of a row with any status other than `integrated`, `superseded`, or `discarded` in any project's `TASK-GRAPH.md` prints `kept <path> (live row)`; a branch on no row prints `kept <path> (no graph row)`. (respec 2) A row with an empty `branch` cell matches no checkout and does not stop `clean`: the test row has an empty `branch` and a live status, and a task checkout whose path equals that status string, on no other row, prints `kept <path> (no graph row)`; a test fails if the parse shifts `status` into the branch field. The branch is the checkout's path under `<root>`: a task checkout whose HEAD is on a different branch is judged by its path (a test fails if `clean` reads HEAD).
- [ ] (respec 1) The walk is unbounded and does not descend into checkouts: a task checkout `debug/<id>` two levels down and a task checkout of a three-segment branch `a/b/c` at `<root>/a/b/c` are each found and judged (the three-segment one removed when its only row is retired, kept as `live row` when live); a checkout nested inside another checkout's tree is not judged. Plain dirs the walk passes through are never printed. After a nested checkout is removed, its now-empty parent dirs below `<root>` are gone and `<root>` stays; a parent that still holds another checkout stays.
- [ ] `clean` removes a task checkout whose branch appears only on retired rows (`integrated`, `superseded`, or `discarded`) in a `TASK-GRAPH.md`, or on any row in a project's `ARCHIVE.md` (built by `graph.sh archive`). When the same branch has a live row in another project's graph, the checkout is kept as `live row`. The test fails if `clean` reads only the calling project's graph, or only `TASK-GRAPH.md` and not `ARCHIVE.md`. (respec 2) An archive row whose `status` cell is not a retired one still counts as retired: the checkout is removed.
- [ ] (respec 2) A failing graph read stops `clean` before any removal: with a project whose `TASK-GRAPH.md` has no `| id |` table header, plus a task checkout that is otherwise removable (only retired rows) and an own-slug tmp dir, `clean` exits 1 with a `checkout.sh: ` prefixed message on stderr, and both the checkout and the tmp dir remain. A test fails if `clean` skips the unreadable file or removes anything before step 1 completes.
- [ ] (respec 1) `clean` prints `kept <path> (no checkout tag)` for an untagged clone (one case each: no `code-factory.checkout`, an unknown value, `scratch` with no `code-factory.project`) and never removes it, whatever the graph rows say about a branch of that path.
- [ ] `clean` prints `kept <path> (legacy worktree)` for a legacy worktree (built with `Scratch.legacy_worktree`) and does not touch it. When a removal fails (a test makes it fail), `clean` prints `kept <path> (remove failed)`, goes on to the next entry, and exits 0. With nothing to do, or with `<root>` missing, it prints nothing and exits 0. Every `kept` line's reason is one of the design's closed list.
- [ ] `clean` is idempotent: a second run right after the first prints only the `kept` lines, the same ones as the first run.
- [ ] Existing `task`, `fetch`, and `remove` behavior is unchanged: pre-existing tests keep their assertions (except an unknown-subcommand case per Scope item 4). The header documents `scratch` and `clean` with exit codes, line formats, and the full `clean` reason list, and `convert` is not named in it as implemented. `CHANGELOG.md` `## Unreleased` covers them. `bash -n scripts/checkout.sh` passes, and `commands.lint`, `commands.unit`, and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-14

- Underspecified: tmp dir names could not be split into slug and leaf (`.tmp-<slug>-<leaf>`), so the prefix-slug clean test had no rule; `scratch` would remove a plain dir holding task checkouts; `clean` had no rule for untagged clones, a branch deeper than two segments, or rows with empty `branch` cells; Risk was understated given the order-dependent `scratch` and `clean` paths.
- Changed: Scope and criteria follow the revised design (`.tmp-<slug>@<leaf>` owner rule, `@`-free slug check, scratch existing-path rows, unbounded checkout walk, path-to-branch, tag validity, `no checkout tag` and the closed reason list, parent cleanup, ordered clean steps, empty-branch skip); tests hand-build the second project; Risk is high.
- No branch work exists yet (ENG-003 not started), so nothing is invalidated.

## Re-spec 2 - 2026-11-14

- Underspecified: a `graph.sh` failure in `clean` step 1 had no rule (a skipped file could let a live checkout be removed); the `.git/worktrees` absence check contradicted the legacy-worktree cases; "fetched in argument order" was not observable; the empty-branch row could pass with a parse that collapses empty fields; archive rows' status was not said to be ignored.
- Changed: step 1 finishes before any removal and a `graph.sh` failure exits 1 with nothing removed, tmp dirs included (new criterion); `.git/worktrees` check split by whether the case builds a legacy worktree; argument-order sentence dropped; Scope states the `graph.sh list` output shape and empty-field parse, and the empty-branch test row carries a live status; archive status is ignored.
- No branch work exists yet (ENG-003 has no branch), so nothing is invalidated.

## Re-spec 3 - 2026-11-14

- Underspecified: the listed-task-branch source said only "a task checkout first, else origin", so a scratch clone, untagged clone, plain dir, file, or symlink at `<root>/<branch>` had no rule, and the legacy-worktree exit 5 was not ordered against removing a leftover at `<root>/<name>`.
- Changed: Scope item 2 follows design/M1.md Contracts "Edge rules" (only a `task`-tagged clone is a source; other kinds count as absent and fall through to `origin/<branch>`; a legacy worktree there exits 5 for any listed branch before any change, before a leftover is removed); the source criterion now says tagged `task`, and two criteria cover the fall-through kinds and the legacy exit 5.
- No ENG-003 or ENG-004 branch exists yet, so nothing is invalidated.
