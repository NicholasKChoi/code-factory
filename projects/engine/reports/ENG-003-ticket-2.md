# ENG-003 ticket report 2 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-003-checkout-sh-task-fetch-remove.md
Base read: origin/main d0b15a2 (unchanged since spec-gate 1). Lint: clean.

## Summary

ENG-003, "Add checkout.sh with task, fetch, and remove", component scripts, about 250 business-logic lines, depends on ENG-001. I re-specced it against spec-gate report 1. The four gaps and the notes are folded in as stated rules in Scope and `(respec 1)` criteria:

1. Clone contents: the clone holds its own branch plus the task branches fetched into it (the bare-name `<base>`). A create from an `origin/<x>` base holds only its own branch. This is fixed in both the Scope Clone method and the criterion.
2. Create race: `mv -T` replaces an empty directory. Scope now requires that the final move never replace anything that appeared at the target, and leaves the mechanism to the implementer. The criterion has one case each for an empty dir, a non-empty dir, and a file. Updated the assumption to match.
3. Dirty-tree rule (my decision): the tree is dirty when `git status --porcelain --untracked-files=no` prints anything. A move (checkout, fast-forward, or reset) that would overwrite an untracked file exits 4 and touches nothing. The script must check before `reset --hard`, which does not refuse on its own. Other untracked files neither block a move nor trigger `warn:`, and they survive the move. The criterion covers both sides.
4. No-`gh` check: the test installs a `gh` stub that logs every call and asserts the log is empty. It also asserts origin's refs are unchanged.

Notes:
- Dropped `/proc` from the assumptions.
- Added these assumptions: offline fetch exits non-zero, fetch into the checked-out HEAD is refused, and checkout and `merge --ff-only` refuse to overwrite untracked files while `reset --hard` does not.
- New rule (my decision): `task <b> <b>` (bare-name base equal to the branch) exits 2 before any change.
- New rule (my decision, filling a gap in the design's remove table): `remove` deletes only a path that passes the checkout test (`.git` is a directory and `code-factory.checkout` is set). Any other existing path, such as `remove debug`, exits 2 with `not a checkout: <path>` and is left as it is.

## Diagrams

Unchanged: a component flowchart (code repo, origin, stacked task checkouts) and the read/act/record flowchart for `task`.

## Open questions

none

## Overlap

None. ENG-004 (scratch, clean) and ENG-005 (migration) extend this script. ENG-004 can reuse the new checkout-test helper.

## Branch work

None exists, so nothing is invalidated.
