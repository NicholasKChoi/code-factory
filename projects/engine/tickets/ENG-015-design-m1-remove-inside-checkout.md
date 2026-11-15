# ENG-015: Document remove's inside-checkout and bad-worktreeRoot exits in design/M1.md

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents (the design doc is the contract `checkout.sh` and its callers are checked against)
- **Unverified assumptions**: none
- **LOC estimate**: ~6 doc lines (`design/M1.md`, the `checkout.sh remove` table and the exit-code table)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md line 11 (ENG-003 review 1)

## Context

`scripts/checkout.sh` `cmd_remove` calls `refuse_inside_checkout` and exits 2 with `inside checkout <ancestor>` when a path segment above the target is a checkout. `load_factory` exits 2 with `bad worktreeRoot <value>` when `worktreeRoot` is absolute or holds a `.` or `..` segment. The `design/M1.md` section `checkout.sh remove` has no row for either, and the exit-code table's exit 2 row names the inside-checkout case only for `task`. The `task` table already has the inside-checkout row, so the two subcommands state the same refusal differently.

## Scope

Edit `$PROJECT_DIR/design/M1.md` only; change no code.

- `### checkout.sh remove` table: add a row for a name whose ancestor below `<root>` is a checkout (`remove debug/x` while `<root>/debug` is a checkout): exit 2, message names the inside-checkout ancestor, nothing touched, checked with the args. Match the wording of the `task` table's row for the same case.
- Add the `worktreeRoot` rule where all subcommands share it (the Root bullet in Contracts, and the exit 2 row): an absolute `worktreeRoot`, or one with a `.` or `..` segment, is exit 2 for every subcommand that loads the factory. Source of truth is `load_factory` in `scripts/checkout.sh`.
- Exit-code table, exit 2 row (respec 1): the clause "`scratch` or `remove` target that is a task checkout, an untagged clone, another project's scratch (`scratch` only), or a plain dir holding a checkout" is wrong for `remove`, because `cmd_remove` removes task checkouts. State only what `cmd_remove` does: `remove` refuses an untagged clone, a plain dir holding a checkout, a path or ancestor that is a file or symlink, and an inside-checkout ancestor; the task-checkout and another-project's-scratch refusals are `scratch` only. Make the inside-checkout case apply to `task` and `remove` (and the bad `worktreeRoot` case to any). Check the `scratch` table and `clean` rows: `scratch` names cannot contain `/`, so no inside-checkout row is needed there; state that if the doc is otherwise ambiguous, so `scratch` and `clean` read consistently with `remove`.
- `### checkout.sh remove` table (respec 1, optional): add a row for a path or ancestor that is a file or symlink (`not a directory: <path>`, exit 2, nothing touched). If added, the exit 2 row names it for `remove` as well as `task`; if not, the exit 2 row still must not contradict `cmd_remove`.
- Keep the `<ancestor>` form the `task` row uses for the inside-checkout message (the code prints the full ancestor path).
- Read `cmd_remove`, `cmd_scratch`, `cmd_clean`, and `load_factory` at the base before editing, and state only what they do.

**Out of scope:** any change to `scripts/checkout.sh`, its tests, or other design sections; M1 Decisions lines.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The `checkout.sh remove` table has a row for a name with a checkout ancestor below `<root>`, giving exit 2, naming the ancestor in the message, and touching nothing; it agrees with `cmd_remove` in `scripts/checkout.sh`.
- [ ] The design doc states that an absolute `worktreeRoot`, or one with a `.` or `..` segment, exits 2 for every subcommand, matching `load_factory`.
- [ ] The `remove` inside-checkout row uses the same exit code, message form, and "touch nothing" wording as the `task` row, and the exit-code table's exit 2 row covers both. (respec 1)
- [ ] The exit 2 row does not list a task checkout as a refused `remove` target, and every refusal it lists for `remove` is one `cmd_remove` makes. (respec 1)
- [ ] No other section of `design/M1.md` changes meaning, and no file outside `design/M1.md` is edited.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the existing exit 2 row wrongly lists a task checkout as a refused `remove` target, and the ticket assumed the row was correct (spec gate 1 notes).
- Changed: Scope and criteria now correct that row, optionally add the `not a directory` row for `remove`, and keep the `<ancestor>` form.
- Standing: no branch work exists; the ticket is otherwise unchanged.
