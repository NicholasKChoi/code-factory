# ENG-004 spec-gate 3

Verdict: READY

Base read: `origin/main` (after `git fetch origin`) has no `scripts/checkout.sh` and no `tests/` dir. ENG-003 is still `needs_spec` with no branch, so its helpers cannot be read in code. Checked against design/M1.md, ENG-003's ticket (re-spec 3), `scripts/graph.sh`, INVARIANTS.md, REPO.md, PROJECT.md.

## Gate 2 gaps, all closed

1. A failing graph read in `clean` step 1: Scope item 3 now says step 1 finishes reading every file before any removal, and a `graph.sh` failure exits 1 with a `checkout.sh: ` stderr message and removes nothing (tmp dirs included). A criterion covers it (header-less `TASK-GRAPH.md`, plus a removable checkout and an own-slug tmp dir). Confirmed against `graph.sh`: with no `| id |` header it prints `no table header starting with | id |` and exits 1.
2. `.git/worktrees` check: now split by whether the case builds a legacy worktree. The legacy case asserts the admin dir is unchanged and nothing else appears.
3. The unobservable "argument order" sentence is gone.

Gate 2 notes are also folded in: the tab-collapse parse warning with an empty-branch row carrying a live status, and "archive row counts as retired whatever its status".

## Checks

- Grounded scope: `scripts/checkout.sh` is ENG-003's file. The ticket names no helper function, so nothing is stale. `graph.sh list` prints the id first, then the named columns, tab-separated, and an empty cell prints as an empty field (`graph.sh` lines 70-76).
- Criteria: each has an observable outcome. No search criterion over code. No pinned counts or lists beyond the design's closed reason list. No test depends on a changed default. The only existing-test interaction is ENG-003's unknown-subcommand case, covered by the Scope item 4 rule.
- Open questions: none. Decisions: PROJECT.md has none and the body follows the design tables (scratch and clean ordering, existing-path rows, reason list, exit codes).
- Invariants: "Merging stays gated" and "Rules agree across agents" are named. Criteria add no `gh` call, and one criterion enforces that with a logging stub.
- Contracts: signatures, stdout lines, and the config table match the design. `Scratch.add_row`, `Scratch.legacy_worktree`, and `graph.sh archive` match the fixture contract.
- Dependencies and size: Depends on ENG-003 (ENG-001 is transitive), ~200 LOC business logic.
- Diagrams: data flow and the order-dependent `clean` path are present.
- On merge: `none`. Risk: high, which matches the order-dependent deletes.
- Docs: the `checkout.sh` header and the CHANGELOG are in Scope. The prompts belong to ENG-006.
- Input validation: positional args only, under the threshold.
- No throwaway work: there is no overlap with ENG-005 (`convert` reuses the walk) or ENG-006.
- Unverified assumptions: the happy path is listed (clone then fetch, local-path fetch into a detached clone, detach to a branch-only SHA, local config read, `mv -T`, `graph.sh` on an archive, `mktemp` with `@`).

## Notes (non-blocking)

- The design's clone contract says a clone holds no local branches other than its own and the fetched task branches. For a scratch, that means the default local branch the clone creates (for example `main`) must be dropped once HEAD is detached. No criterion asserts it for scratch. Suggested addition to the "listed task branch present" criterion: the scratch's `refs/heads/*` is exactly the listed branches, and no local `main` remains. The implementer can follow the design without it, but a review would otherwise have no test to enforce it.
- The Unverified assumptions name `git clone --no-checkout`, but ENG-003 leaves the clone method to the implementer. Worth rewording to "the shared clone helper", so the list does not pin a method the helper may not use.
- Scope item 4 says "the implementer lists every test it edits", but acceptance-test writes and edits `test_checkout.py`, not the implementer. Read it as "whoever edits an existing test", or say acceptance-test.
- `clean` over `projects/*/`: a project dir with no `TASK-GRAPH.md` or `ARCHIVE.md` is silently skipped (that is not a `graph.sh` failure). Intended. The ticket could say so in one clause.
- Re-check Scope item 1 (which helpers exist only inline) once ENG-003 has a branch. No code is readable yet.
- A scratch when `<root>` does not exist yet relies on ENG-003's helper creating it (carried from gate 2).
