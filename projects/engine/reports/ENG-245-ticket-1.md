# ENG-245 ticket report 1

No ticket written. Launch Type was Chore (Milestone none); the change is not a Chore and needs a design decision, so I am reporting it instead.

## Why it is not a Chore

- Lifting the milestone refusal in `scripts/refresh.py` `graph_row` makes `merge.sh refresh` push `update-branch` into milestone PRs. That is new owner-visible behavior: a force of a new head on a PR the owner watches.
- It changes pre-existing test assertions: `tests/acceptance/test_merge.py` pins the `("milestone row", [("ENG-091", "M1", "in_review", "12")], None)` case as a skip, and the `merge.sh` header (line ~47) states "milestone none".
- It is not a Bug. ENG-236 deliberately scoped it out ("milestone PRs ... they stack, so pushing a base merge into one is a separate decision, and `refresh` stays `milestone=none`"). Today's behavior is intended, not wrong.
- A Feature needs a milestone, and Milestone is `none`, so no standalone Type fits.

## Design decision needed (owner or designer)

- A milestone PR that is the bottom of a stack with PRs above it: `update-branch` gives it a new head, which leaves the PRs above behind. `refresh.py` `read_pr` already skips a PR whose base is not the base branch, but it does not detect PRs stacked above it. Options: refuse a milestone PR with an open PR based on its branch (as `rebase.sh` does), or let the stack callers handle it.
- `commands/manage.md` Mode `run` step 0.5's refresh selection also restricts to `milestone=none`, so the manager side changes too (ENG-242 edits the same paragraph, so a Depends-on would be needed).
- ENG-242 does not touch `scripts/refresh.py` (prose only, `commands/manage.md` step 0.5). The overlap is on `manage.md` only, if this is later written.

If the owner decides to allow it, the ticket would be a Bug or Feature-style change of about 20 lines of code in `graph_row`, the `merge.sh` header, step 0.5's selection, `docs/guide.md`, and the `test_merge.py` and `test_refresh` rows. That is well under the size limit.

## Verdict
verdict: NEEDS_DESIGN
