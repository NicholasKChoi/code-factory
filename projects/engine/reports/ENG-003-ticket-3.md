# ENG-003 ticket re-spec 2

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-003-checkout-sh-task-fetch-remove.md
Lint: `ticket-lint.py` passes with no output.

## Summary

ENG-003, "Add checkout.sh with task, fetch, and remove (clone-based task checkouts)", component scripts, Risk high, ~320 LOC (up from ~250), depends on ENG-001. It now matches the revised design/M1.md:
- The project-slug rule: exit 2 `bad project slug <slug>` in every subcommand.
- Tmp dirs named `.tmp-<slug>@<leaf>-XXXXXX`, always directly under `<root>`, where leaf is the branch's last segment.
- The tag-of-a-clone rule: `task`, or `scratch` with a non-empty project; anything else is untagged and never removed.
- Path-to-branch.
- The unbounded checkout walk, written as a reusable helper.
- Parent cleanup.
- New `task` refusals: exit 1 `not a task checkout: <path>` for an untagged clone or a scratch checkout, and exit 2 `inside checkout <ancestor>`, checked together with the args.
- The new `remove` table:
  - A plain dir with no checkout under it is removed. This replaces respec 1's exit 2 rule.
  - A dir that holds checkouts exits 2 with `<path> holds checkouts`.
  - An untagged clone exits 2 with `untagged clone <path>`.

The design's `remove` table does not cover a file or symlink at the path. I filled that gap the way the `scratch` table does: exit 2, path left intact.

Respec 1 content is kept and checked against these changes: dirty-tree, create race, base equals branch, no-`gh`, and fetch. Criteria tagged `(respec 2)` cover:
- the three-segment create
- the tmp dir name and the `@` slug
- the config having no `code-factory.project`
- the `task` refusals, including the ancestor checkout
- `remove` of another project's scratch
- parent cleanup
- the `remove` refusals, with the walk's depth and symlink cases

Unverified assumptions add three items: `mktemp` with `@` in the template, `config --local` scoping, and `rmdir` safety.

## Diagrams

- Data-flow flowchart (unchanged).
- `task` read/act/record flowchart, updated with the slug and ancestor checks and the path-kind refusals.
- New `remove` state diagram.

## Open questions

None.

## Overlap / notes

- ENG-004 (needs_spec) still describes ENG-003's helpers with the old tmp name `.tmp-<slug>-<leaf>-XXXXXX`. Its re-spec should use `.tmp-<slug>@<leaf>-XXXXXX` and reuse ENG-003's walk, tag-check, and parent-cleanup helpers, not write its own.
- Path-to-branch as an inverse helper is left to `clean` (ENG-004); ENG-003 writes it only if it calls it.
- No overlap where another ticket deletes ENG-003's work.
