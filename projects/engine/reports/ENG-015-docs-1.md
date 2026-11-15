# ENG-015 docs report 1

- Ticket: ENG-015. Branch: eng-015-design-m1-remove-inside-checkout (not created, see below).
- Tip SHA: none. Nothing committed.
- Checkout path: none. Edited `$PROJECT_DIR/design/M1.md` in place.

The only file the ticket allows is `design/M1.md`, which lives on the state branch, not in the code repo
that `checkout.sh task` clones. A task branch would hold no change, so I skipped `checkout.sh` and did
not commit. The state dir already has uncommitted manager edits (TASK-GRAPH.md, reports), so the
manager commits `design/M1.md` with the state.

## Docs touched

- `/home/choin/git/code-factory/.claude/code-factory/projects/engine/design/M1.md`: Contracts Root bullet,
  exit-code table exit 2 row, `checkout.sh remove` table (three new rows).

## Doc claims

- Root bullet: "An absolute `worktreeRoot`, or one with a `.` or `..` segment, is exit 2 (`bad worktreeRoot <value>`) for every subcommand, `convert` included." True: `load_factory` (checkout.sh:121) dies 2 on `$wr == /*`, `*/../*`, `*/./*`; called from `load_context` (task, fetch, remove, scratch, clean) and `cmd_convert` (line 807).
- Exit 2 row: "an absolute `worktreeRoot` or one with a `.` or `..` segment (any subcommand)". Same as above.
- Exit 2 row: "`task` or `remove` path inside another checkout (an ancestor below `<root>` has a `.git`), or the path or an ancestor below `<root>` is a file or symlink". `refuse_inside_checkout` is called in `cmd_task` (line 418) and `cmd_remove` (525); `blocked_ancestor` in both (416, 524); `cmd_remove` kind `link | file` (531) and `cmd_task` (417) handle the path itself.
- Exit 2 row: "`remove` target that is an untagged clone or a plain dir holding a checkout". `cmd_remove` `untagged` (532) and `plain` -> `refuse_holding_checkouts` (534).
- Exit 2 row: "`scratch` target that is a task checkout, an untagged clone, another project's scratch, or a plain dir holding a checkout". `clear_scratch_path` (551-570).
- Exit 2 row: "`scratch` names contain no `/`, so a scratch path has no ancestor below `<root>` and the inside-checkout and ancestor rules do not apply to it". `valid_scratch_name` regex `^[A-Za-z0-9][A-Za-z0-9._-]*$` (`cmd_scratch`); `cmd_scratch` calls neither `refuse_inside_checkout` nor `blocked_ancestor`.
- Exit 2 row: "`clean` takes no name". `cmd_clean` takes only `<PROJECT_DIR>`; its checkout removals judge walk results, not a name.
- remove table: "path is a file or a symlink | Exit 2 (`not a directory: <path>`). Left intact." `cmd_remove` line 531.
- remove table: "an ancestor ... is a file or a symlink | Exit 2 (`not a directory: <ancestor>`), checked with the args." `cmd_remove` line 524.
- remove table: "an ancestor of the path below `<root>` has a `.git` (`remove debug/x` while `<root>/debug` is a checkout) | Exit 2 (`inside checkout <ancestor>`), checked with the args. Touch nothing." `refuse_inside_checkout` (174-182), run before any removal. Wording matches the `task` row.

## Removed claims

- "`scratch` or `remove` target that is a task checkout, an untagged clone, another project's scratch (`scratch` only), or a plain dir holding a checkout": wrong for `remove`, since `cmd_remove` removes a task checkout (no `task` case in its `case`). Split into per-subcommand lists above.

## CONTEXT.md Design docs rows

None to add or change; no doc moved or renamed.

## Checks

- Lint, codegen: not applicable (Markdown in the state dir; `commands.lint` covers scripts and Python only).
- Links: no links added.
- No file outside `design/M1.md` edited; no code changed.

## Out-of-scope findings

None. Minor: `cmd_remove` checks `blocked_ancestor` before `refuse_inside_checkout`, so an ancestor that is a symlink with a `.git` reports `not a directory`; the doc rows state this order implicitly (both exit 2).

## Status

needs_review
