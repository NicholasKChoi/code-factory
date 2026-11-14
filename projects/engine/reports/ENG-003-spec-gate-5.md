# ENG-003 spec-gate report 5

Verdict: READY

Read the whole ticket against the amended design/M1.md (Contracts "Edge rules", exit-code table, the `task`, `fetch`, `remove` tables) and the ENG-001 fixture at its branch tip.

## Re-spec 5 changes: checked

- Non-directory on the task path or an ancestor: Scope and the `task` diagram match the design (exit 2 with the args, left intact). The criterion covers the file and symlink cases for both the path and an ancestor.
- Source checkout rule: matches the design's `fetch` row and Edge rules. Only a task-tagged clone counts; any other kind falls through to `origin/<branch>`; a legacy worktree is exit 5 before any change, for `fetch` across all listed branches. The criteria assert observable outcomes: refs unchanged including the first branch, no checkout or `.tmp-*` dir, an existing checkout unchanged.
- `<base>` form: `origin/` prefix is the origin form and everything else, `main` included, is a bare name. Both criteria can fail against a wrong implementation.
- Exit 5 message: matches the design's exit-code table. The criterion states required content (both remedies) and not exact wording.
- No contradiction between the ancestor `.git` rule (exit 2, `inside checkout`) and the ancestor file or symlink rule (exit 2, names the path); both are exit 2 before any change.

## Other checks

- Existing tests: grep of `bot/tests` and `scripts/*.py` finds no dependence on `allow.sh`, `code-repo.sh`, or checkout behavior, so the Scope claim holds. The `CHANGELOG.md`, `commands/init.md`, and `allow.sh` hits are doc text only. `allow.sh` has a header list and rule array that Scope edits. `code-repo.sh` already reads `code-factory.repo` with `config --get`, so the header-only change is correct.
- Fixture: `Scratch.legacy_worktree` and `Scratch.run` exist on the ENG-001 branch as the ticket uses them. `run` joins `PLUGIN_ROOT` to an absolute script path.
- No search criteria over code, no stale pins, no quoted code names. Open questions: none. Invariants, On merge (`none`), Risk (`high`), and Unverified assumptions are consistent with the Scope. The legacy-worktree, ancestor-file, and symlink cases rely on `git worktree add` and symlink support; both fall under the existing "hardlinks available" test-environment assumption in spirit.
- No overlap with ENG-004, ENG-005, or ENG-006 work: they reuse the helpers and extend the header and dispatch.

## Notes (non-blocking)

- Exit 5 criterion: the script path and factory dir in the message come from the script. `FACTORY_DIR` is `realpath`-ed, so the test should compare against the realpath of the fixture's factory dir (matters only if `TMPDIR` is under a symlink). The script path is `PLUGIN_ROOT/scripts/checkout.sh` as `Scratch.run` passes it.
- Size: ~320 LOC is the ticket's estimate; with the walk, tags, edge rules, create race, and reconcile it may land near the ~400 line limit. If tech-lead sees it exceed that, split `fetch` and `remove` out. Not a spec gap.
- ENG-001 must be `integrated` first (the ticket states this); TASK-GRAPH shows it `needs_review`.
