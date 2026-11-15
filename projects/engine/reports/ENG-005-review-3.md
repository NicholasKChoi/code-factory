# ENG-005 review 3 (delta: d3638a8..714628c)

Verdict: APPROVE

## Scope
Delta mode for Rework 2 (CI failure). `git diff d3638a8..714628c` touches only
`tests/acceptance/test_task_clones_migration.py` (+4/-1) in
`test_origin_refs_come_from_origin_including_a_branch_pushed_after_the_worktree`.
`scripts/checkout.sh` has no change in the delta (`git diff d3638a8..714628c -- scripts/checkout.sh` is empty).

## Blocking findings
None.

## Check of the change
- The filter drops only lines starting with `refs/remotes/origin/HEAD ` (trailing space, so the match is
  exact on the refname; `refs()` emits `%(refname) %(objectname)`). Every other ref under
  `refs/remotes/origin` is still compared by exact equality, name and SHA, against origin's
  `refs/heads` rewritten to `refs/remotes/origin/`.
- So the test still pins what it pinned: an extra ref copied from the code repo, a missing branch, or
  a stale SHA still fails the equality. `late` (pushed after the worktree, and asserted absent from the
  code repo before conversion) must still appear with origin's SHA, and `assertIn(".../late", want)` is
  unchanged.
- Join consistency: `fixture.git` returns `stdout.strip()` (tests/acceptance/fixture.py:72), so
  `"\n".join(...)` of the filtered lines matches `want`'s format; on git 2.43 (no HEAD symref) `got`
  equals the unfiltered output.
- Failure path checked: the test still fails if checkout.sh fetched from the code repo instead of
  origin (no `late`, and code-repo-only refs would appear), so it can still fail.
- The comment ("git 2.48+ fetch also creates the refs/remotes/origin/HEAD symref") is accurate: git
  2.48 made `remote.<name>.followRemoteHEAD` default to create on fetch.

## Lint
`commands.lint` at 714628c: passes.

## Acceptance criteria
No criterion tagged in this rework; the earlier criteria were passed in review 2 at d3638a8 and the
delta changes no production code. The test this rework edits still pins its criterion (origin refs come
from origin, including a branch pushed after the worktree): pass.

## Invariants
The delta touches no production path, so no invariant changes.

## Bot reconciliation
No reviewBot block applies to this delta; none run.

## Non-blocking notes
- "it names no branch" is loose wording: the symref points at origin's default branch. It is not a
  branch ref itself, which is what the comment means. Not blocking.
- I accidentally started the single edited test while checking the change (it errored on import path
  under a bare `python3 -m unittest` from a temp worktree). No result was used. Coverage is judged by
  reading.

## Coverage
Reviewed: delta diff, the `refs` helper (test_task_clones_migration.py:50), `fixture.git`
(fixture.py:67-72), and that the delta leaves scripts/checkout.sh unchanged. Did not re-review the
rest of the branch (delta mode; the delta changes no other test file).
