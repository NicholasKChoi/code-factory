# ENG-312: Document code-repo's resolution rules and failure exit in the guide

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated (Paths include `scripts/**`; this ticket only describes `scripts/code-repo.sh` and changes no script)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (docs only; one table row or short paragraph in `docs/guide.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md `(docs)` item [follow-up ENG-311]; reports/ENG-311-ticket-3.md `## Proposed docs item`

## Context

`scripts/code-repo.sh` is how every other script, hook, and agent prompt finds the code repo's main checkout from a state dir, a task or scratch checkout, or a worktree. No file in `docs/` or `README.md` states its resolution order or that it fails outside a git repo. The script's own header is already accurate at the base, so the gap is the guide.

## Scope

One file: **`docs/guide.md`**, section "Where state lives" (the table of State dir and Checkouts). Add a statement, as a table row or a short paragraph under the table, describing the code repo lookup. It describes `scripts/code-repo.sh` (the script's top-level flow: the `git config --get code-factory.repo` read, the `git rev-parse --path-format=absolute --git-common-dir` fallback, the `dirname` of the result). Claims to add, each to be checked against the script at `origin/main`:

1. The script prints the code repo's main checkout for a path (default: the current directory); stdout is that path alone.
2. Resolution order: the `code-factory.repo` value in the path's git config when set and non-empty (the state dir and each checkout are separate clones that `init-state.sh` and `checkout.sh` tag with it, so their own git dir does not lead back); otherwise the parent of `git rev-parse --git-common-dir`, which gives the main checkout from the code repo itself or any of its worktrees. The config key is `code-factory.repo`; no key named `code-repo.repo` exists.
3. Failure: for a path outside any git repo with no `code-factory.repo` config, or a path that does not exist, it prints nothing on stdout, writes git's fatal message on stderr, and exits non-zero (128 today, from git's `rev-parse`). Callers treat that as a failure rather than a path.

Write the doc without the script's file extension where it can (a later port renames the file), and state the exit as "non-zero" with 128 as an example only if the sentence stays true across a port. Do not quote measured output.

Docs and comments the change makes untrue: none. The doc, prompt, and script-header searches found no statement about the script that this addition contradicts; the callers' comments already describe a failing call as a failure, and the script's own header already states the `code-factory.repo` source and exit 128.

**Out of scope:** any code, test, or script header change; the ENG-269 port of the script to Python; other docs sections.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `docs/guide.md` states that the code-repo script prints the code repo's main checkout, resolving from the `code-factory.repo` git config first and otherwise from the parent of git's common dir (review checks against the script's flow at `origin/main`)
- [ ] `docs/guide.md` states that, outside a git repo with no `code-factory.repo` config or for a nonexistent path, the script prints nothing on stdout and exits non-zero with git's message on stderr (review checks against the script's behavior at `origin/main`)
- [ ] No doc names a `code-repo.repo` config key
- [ ] No INVARIANTS.md regressions

## Open questions

none
