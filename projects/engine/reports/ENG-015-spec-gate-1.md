# ENG-015 spec gate 1

**Verdict: READY**

Checked at origin/main: `scripts/checkout.sh` (`load_factory` l.112-125, `refuse_inside_checkout` l.174-182, `cmd_remove` l.519-538, `load_context` callers) against `design/M1.md`.

- Grounded: the code facts match. `refuse_inside_checkout` dies 2 `inside checkout <abs ancestor>`. `load_factory` dies 2 `bad worktreeRoot <value>` for an absolute value or a `.` or `..` segment. `task`, `scratch`, `fetch`, `remove`, `clean` reach it through `load_context`; `convert` calls `load_factory` directly. So "every subcommand" is correct.
- The M1.md `remove` table (l.373) has no inside-checkout row. The `task` table row (l.336) has the wording to copy. The Root bullet (l.53) and the exit 2 row (l.101) are where the `worktreeRoot` rule goes.
- No search criteria over code, no tests affected, no open questions. Standalone docs-only change that records existing behavior, so no owner decision is needed. No overlap with other open tickets in TASK-GRAPH.

## Notes (non-blocking, the implementer should handle)

1. The exit 2 row (M1.md l.101) says "`scratch` or `remove` target that is a task checkout ... (`scratch` only)". That is wrong for `remove`: the `remove` table and `cmd_remove` remove task checkouts. The ticket says "`remove` is already listed for refused targets", which suggests the row is correct. When editing that row, the implementer should state only what `cmd_remove` does. Refusals for `remove` are an untagged clone, a plain dir holding a checkout, a non-directory target or ancestor, and an inside-checkout ancestor. The task-checkout and another-project's-scratch refusals apply to `scratch` only.
2. `cmd_remove` also exits 2 `not a directory: <path>` for a file or symlink target or ancestor. The `remove` table lacks that row, and the exit 2 row names it only for `task`. The ticket's scope does not require it. Add it or leave it, but the exit 2 row must not contradict the code.
3. The code message carries the full ancestor path (`inside checkout <root>/debug`). The `task` row writes `<ancestor>`. Keep that form for consistency.
4. Criterion 3 ("state it the same way") is checkable by comparing the two rows. Rewrite option: "the `remove` row uses the same exit code, message form, and 'touch nothing' wording as the `task` row".
5. The ticket is Milestone `none` but edits `design/M1.md`. This is fine for a docs fix, but the manager should confirm no M1 ticket in flight is editing the same tables.
