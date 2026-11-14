# ENG-004 spec-gate 4

Verdict: READY

Base: `origin/main` after `git fetch origin`. It has no `scripts/checkout.sh`, so code cannot be read; ENG-003 still has no branch. Checked the re-spec 3 lines against design/M1.md and ENG-003's ticket (re-spec 5).

## Re-spec 3 lines vs the amended design

- Source rule (Scope item 2, the "source" and "fall-through" criteria): the design's Edge rules and the `fetch` table say the source is `<root>/<branch>` only when that is a clone tagged `task`. A scratch clone, untagged clone, plain dir, file, or symlink there counts as absent and falls through to `origin/<branch>`, else exit 3. The ticket matches. It also says to share the code with `fetch`, and it matches the design line that one source rule serves `task`, `fetch`, and `scratch`.
- Legacy worktree at `<root>/<branch>` for any listed branch: the design says exit 5 checked with the args before any change, and an existing `<root>/<name>` is not removed. The ticket says the same, covers every listed branch (valid one first, legacy second), and has a criterion that the leftover stays with its contents. The exit-5 message content points at the design's exit-code table, which names both `/code-factory:upgrade` and the `convert` rerun.
- The fall-through criterion leaves the thing at `<root>/<branch>` intact and covers the exit 3 case when `origin/<branch>` is also absent. This is consistent with the existing not-found criterion.
- Exit codes: 5 for `scratch` appears in the design table's "produced by" column. The ticket's exit-2 and exit-5 existing-path rows match the design `scratch` table row by row.

## Agreement with ENG-003

ENG-003 (respec 5) states the same source rule for `fetch` and the bare-name `<base>`, the same exit 5 before any change for `fetch` (all branches checked with the args), and the same exit 5 message. ENG-004 reuses that helper and does not restate a different rule. No conflict in names: the tmp dir template, tag read, walk, parent cleanup, and slug check are all ENG-003 helpers, and Scope item 1 covers factoring any that are only inline.

## Other checks

No new gaps. Criteria stay observable, there is no search criterion over code, and no pinned counts. Invariants, Contracts, Dependencies, Diagrams, On merge (`none`), Risk (high), Docs (header and CHANGELOG), Input validation (positional args only) and Unverified assumptions hold as in gate 3. The data-flow diagram already shows "task-tagged clones only; else origin".

## Notes (non-blocking)

- Carried from gate 3: assert for scratch that `refs/heads/*` is exactly the listed branches (no leftover local default branch); reword the `git clone --no-checkout` assumption to "the shared clone helper"; Scope item 4 "implementer lists every test it edits" is really acceptance-test's job; re-check Scope item 1 once ENG-003 has a branch.
- The own-project scratch leftover case: if a listed task branch name equals the scratch name's path (`<root>/<name>` is also `<root>/<branch>`), the source rule sees a scratch clone and falls through to origin. This is consistent with the rule; no ticket change needed.
