# ENG-001 spec gate 3

Verdict: READY

Read at local main (d0b15a2; the `git fetch origin` timed out and was backgrounded, and the base files are unchanged by it). Checked locate.sh, code-repo.sh, init-state.sh, run.sh, graph.sh usage, templates/TASK-GRAPH.md, templates/REPO.md, .gitignore, CLAUDE.md, CHANGELOG.md, state REPO.md, design/M1.md (Harness, Isolated env, Harness coverage, REPO.md), TASK-GRAPH.md, PROJECT.md. `scripts/ticket-lint.py` on the ticket prints nothing.

All gate-2 gaps are closed: observables go through `Scratch.run("scripts/run.sh", ...)`, the locate inside-state-dir case uses `with_state=True`, Invariants names both adjacent entries, `<root>/bin` and `<root>/tmp` are stated, and the no-state raise for `add_row` and `legacy_worktree` has a criterion.

## Checks
- Grounded scope: every script named exists; `tests/` is absent at base, as the ticket says. `.gitignore` has no `__pycache__/` entry.
- Locate setups work against the code: legacy `<root>/code-factory` needs `.git` and an absent default `.git`; `code-repo.sh` maps the state dir to code only through `code-factory.repo`.
- init-state cases match the script output strings (`created:`, `exists:`, `cloned: ... from origin`, `from the local branch`, `worktree:`), and the origin URL rule matches the `remote set-url` line.
- Existing tests: no file in `bot/tests` mentions `tests/` or `acceptance`; `commands.unit` is unaffected.
- Risk standard is right: no script, migration, or criticalPaths symbol changes.
- On merge: `; `-separated, no stray `; ` inside items. Matches design REPO.md items except `exemplars`, which is deliberately left to the `test_lock.py` ticket.
- No overlap with other open tickets: ENG-003 to ENG-006 add checkout.sh and the migration and do not touch init-state.sh or locate.sh.
- Unverified assumptions none is fine: real git and bash are used, and the `gh` stub is a fake that the code does not depend on.

## Notes (non-blocking)
- Tests that compare printed paths should compare against `os.path.realpath` of the expected path, because git may resolve symlinks in a temp dir.
- The criterion that `user.name` matches the scratch gitconfig has no pinned value; the test should read the expected name from the fixture's constant or from `<root>/gitconfig`, not a literal.
- The "state branch on origin" init-state case needs a setup the ticket does not spell out (push an orphan or main-derived `code-factory-state` to the bare origin). It is an implementation detail of the test, so it is not a gap.
- The "default has a `.git`" locate case can create `<code>/.claude/code-factory/.git` by hand and stay on `with_state=False`.
