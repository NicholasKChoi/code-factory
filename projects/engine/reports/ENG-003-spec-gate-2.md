# ENG-003 spec-gate report 2

Verdict: NEEDS_SPEC

Read at `origin/main` (d0b15a2); design/M1.md as revised. ENG-001 is still `in_progress` and `tests/` does not exist, as the ticket states. The four gaps from report 1 are closed. The respec 2 additions (slug, `@` tmp dir, tag rule, walk, ancestor refusal, parent cleanup) match the design's Contracts and Behavior rules. Remaining gaps are small.

## Gaps

1. Acceptance criteria ("`task` with a `<base>` that resolves nowhere") - the last sentence, "A test fails if the base is resolved after the clone or the reconcile", cannot hold for a create. `origin/<x>` resolves only after `git fetch --prune origin`. On a create that fetch must run inside the tmp clone, because the code repo's refs must stay unchanged (criterion on `.git/worktrees`, refs and config). The same criterion says a repeat leaves the checkout's "HEAD, tree, and refs" unchanged. The ordering row runs `fetch --prune origin` first, and on a repeat that moves `refs/remotes/origin/*` when origin moved. An implementer would guess between a fetch in the code repo (forbidden) and skipping the fetch. Fix: drop the sentence and state the observable outcome. On a create, exit 3 leaves no directory and no `.tmp-*` under `<root>`. On a repeat, exit 3 leaves HEAD, the working tree, the index, and every `refs/heads/*` unchanged, and the branch is not reconciled (`refs/remotes/origin/*` may update from the best-effort fetch). Keep "no reconcile" as a repeat case where `origin/<branch>` is ahead and stays unapplied.

2. Acceptance criteria (last bullet but one, lint) - `bash -n scripts/checkout.sh scripts/allow.sh` checks only the first file; bash treats the second as an argument. The allow.sh half of the check cannot fail. Fix: "`commands.lint` passes", which loops `bash -n` over `scripts/*.sh`. Drop the two-file command.

3. Acceptance criteria (no `gh` call) - "the fixture's `<root>/bin/gh`" uses `<root>` for the scratch world's root, but Scope defines `<root>` as `$FACTORY_DIR/<worktreeRoot>`. An implementer or acceptance-test may write the stub into the checkout root, where PATH never finds it, so the test passes vacuously. Fix: write "`Scratch.root/bin/gh`" (the stub `stub_gh` rewrites), or "the `gh` first on PATH in the fixture env".

4. Scope and criteria (`task`/`fetch` source and base at a path that is not a plain task checkout) - the design is silent and the ticket fills the gap only for `task`'s own path and for `remove`. Three cases are left to a guess.
   - (a) `task` where `<root>/<branch>` exists but is a file or symlink. The ticket covers a file appearing mid-create, not one present at the start.
   - (b) The per-branch source `<root>/<branch>`, used by `fetch` and by a bare-name `<base>`, is a legacy worktree, an untagged clone, a scratch, or a plain dir. `fetch` "takes the sha from the task checkout when it exists", but the kinds are not applied. A legacy worktree would be read as a source, and a branch outside `<root>/<branch>` could be taken from the wrong repo.
   - (c) `<base>` that starts with `origin/` versus a task branch that is legitimately named `origin/...`. The form is not defined.
   Fix, adding rows to Scope with matching criteria: (a) exit 2, left intact (as `remove` and the design's `scratch` table do). (b) only a clone tagged `task` counts as a source checkout; any other kind at that path is treated as absent for source lookup, and a legacy worktree there is exit 5. (c) a `<base>` beginning `origin/` is the origin form; anything else is a bare task-branch name.

## Notes (non-blocking)

- The race criterion needs a test hook to place the target between the tmp build and the final move. The git-wrapper approach from the tmp-name criterion works (create the path on the first `git` call after the clone). Say so, so acceptance-test does not invent a different one.
- `worktreeRoot: ""` is read with discovery.sh's sed (`[^[:space:]#]*`), which returns the two quote characters, not an empty string. The ticket says missing or `""` means `worktrees`; the implementer must strip quotes. A one-line reminder avoids a `""` directory.
- Fixture `REPO.md` carries trailing `#` comments on `worktreeRoot` (as templates/REPO.md does). The worktreeRoot criterion should keep a trailing comment in at least one case.
- `On merge: none` is acceptable. The prompt ticket (ENG-006) owns telling agents to call `checkout.sh`.
- Checked and fine:
  - Risk `high` (ordering-dependent create, strongModelTriggers: invariant-adjacent, concurrency and order of operations, over 250 lines).
  - Invariants field.
  - Diagrams.
  - Dependencies: ENG-004 and ENG-005 extend this script and do not rewrite it. ENG-004's scope names the same helpers.
  - Docs: no doc enumerates the allow rules; init.md Permissions and guide.md are untouched. `allow.sh` and `code-repo.sh` headers are in Scope.
  - Existing tests: no `bot/tests` file depends on `allow.sh`, `code-repo.sh`, or checkout behavior (grep).
  - Quoted names: `baseBranch` parse, `code-factory.repo` read in code-repo.sh, and locate.sh's use of code-repo.sh all match, so criterion 130 can hold from a clone.
  - `Scratch.legacy_worktree` and `stub_gh` exist in ENG-001's contract.
  - No open questions.
  - Size about 320 lines, under 400.
