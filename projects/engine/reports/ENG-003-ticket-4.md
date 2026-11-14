# ENG-003 ticket report 4 (re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-003-checkout-sh-task-fetch-remove.md

ENG-003 "Add checkout.sh with task, fetch, and remove", component scripts, about 320 business-logic lines, depends on ENG-001. I folded in all four gaps from spec-gate report 2 and the non-blocking notes:

1. **Base that resolves nowhere.** The criterion no longer requires a fetch order. It now states what must be true afterward. On a create, no directory and no `.tmp-*` dir is left. On a repeat, HEAD, the working tree, the index and every `refs/heads/*` are unchanged; `refs/remotes/origin/*` may update. There is also a case where `origin/<branch>` is ahead and the branch must stay at its old sha. Scope item 2 says the best-effort origin fetch on a create runs only inside the tmp clone.
2. **Lint.** The two-file `bash -n` check is replaced with "`commands.lint` passes".
3. **`gh` stub path.** The test stubs `Scratch.root/bin/gh` (the `gh` first on PATH in the fixture env, which `stub_gh` rewrites).
4. **Three cases the design leaves open.** Scope now has a sub-bullet that states each rule so ENG-004 and ENG-005 can point to it, and each rule has its own criterion:
   - (a) If `<root>/<branch>` is a file or a symlink when `task` starts, `task` exits 2 and leaves it intact.
   - (b) For source lookup (`fetch`, and a bare-name `<base>`), only a clone tagged `task` counts. A legacy worktree there is exit 5. Any other kind is treated as absent and the lookup falls through to `origin/<branch>`.
   - (c) A `<base>` that begins `origin/` is always the origin form; anything else is a bare task-branch name.

   design/M1.md says nothing on (a), (b) or (c). The design may want to adopt these rules.

Notes folded in:
- The race test uses the same `git` wrapper hook as the tmp-name criterion.
- The `worktreeRoot` value has its quotes and trailing comment stripped, so no directory named `""` is ever created.
- At least one `worktreeRoot` case keeps a trailing `#` comment.

The task flowchart has a new "file or symlink → exit 2" edge. The `remove` state diagram and the data-flow diagram are unchanged.

ticket-lint passes with no errors.

Open questions: none (none of the findings needed the owner).

Overlap: none new. ENG-004 and ENG-005 extend this script rather than rewrite it. They should reference the three rules in (4) rather than restate them.
