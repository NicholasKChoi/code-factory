# ENG-005 ticket 2 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-005-migration-005-task-clones.md
Lint: `ticket-lint.py` passes with no output.

## Summary

ENG-005, "Add migration 005 and checkout.sh convert (task worktrees become clones)". Component scripts, Risk high, ~170 business-logic LOC, Depends on ENG-003 (must be `integrated`). Re-spec 1 folds in the revised design/M1.md and spec-gate 1:

- Design change: `convert` finds legacy worktrees with ENG-003's checkout walk (unbounded depth, symlinks skipped, root-level `.tmp-*` skipped, checkouts not descended into), not a depth-2 scan. New criteria cover a three-segment `a/b/c` worktree, a symlinked worktree that is not followed, an untouched root-level `.tmp-*`, and a nested `.git` mount point. The converted clone is tagged `code-factory.checkout=task` with no `code-factory.project` (a valid task tag), and `task` reuse must not see it as untagged. The tmp/slug rule does not apply to `convert` (it uses `<worktree>/.cf-convert.XXXXXX`). Scope now says so.
- Gap 1: the `bash -n a b` criterion is replaced by `commands.lint`, which checks every `scripts/*.sh` and `migrations/*.sh` one at a time (checked against REPO.md).
- Gap 2: the version criterion is now a rule: the template's `stateVersion` equals the highest migration number, `state-version.sh` on a template copy exits 0, and at version 4 the output contains a `005-task-clones.sh` `required` line. This holds at the base (4/004) and after the change (5/005).
- Gap 3: `allow.sh` stdout is passed through unchanged before `convert`'s lines, and its stderr goes to stderr. The `cleanup:` line goes on stdout. A new criterion covers this.
- Gap 4: the header lists exit codes 0, 1, 2, 3.
- Notes: the reuse list no longer includes the `.tmp-*`/clone helper. A no-origin criterion was added (exit 1, worktree unchanged). The header states that `removed` deletes a detached worktree's directory, uncommitted files included.

## Diagrams

Both are kept and updated: the cross-component flowchart (with the migration's step order and its exit and output back to upgrade), and the read/act/record flowchart for one conversion (the read node is now the unbounded walk).

## Open questions

- designer: a legacy branch worktree whose HEAD branch differs from its path under `<root>`. The contract says a task checkout's branch is its path and never its HEAD. The `convert` table does not say where `<branch>` comes from. The question is whether `convert` converts it (and on which branch) or skips it with a reason and a `cleanup:` line. The legacy agents made task worktrees at `<root>/<branch>`, so this case only comes up after a manual checkout.

## Overlap

There is no new overlap. ENG-004 also edits the `checkout.sh` header and dispatch, and whichever ticket merges second rebases (already noted). ENG-006 owns the prompt statements and leaves `templates/REPO.md` to this ticket.

## Not done

`git fetch origin` hung past the timeout, so I read code at the local `origin/main` (d0b15a2, the design's stated base). ENG-003 has no branch yet, so its helper names stay unfixed, as before.
