# ENG-295 spec-gate 2

Read at origin/main. ENG-269 is not integrated (status needs_spec, no branch yet), so `scripts/code-repo.py` and the `init-state.sh` header edit are read from ENG-269's ticket only. Lint "path does not exist" errors are all `code-repo.py` / new-file names the ticket marks as new or as ENG-269's end state. Sibling-overlap warnings (ENG-270/271/272 on `commands/init.md`, `commands/upgrade.md`, `README.md`, `test_allow_coverage.py`) touch different lines (`EXEMPT` key, call line); they can run in parallel and rebase cleanly. No gap.

## Checks
- Grounded scope: `scripts/init-state.sh`, `commands/init.md` (lines 22, 26, 30), `fixture.py:170`, `test_init_state.py:15`, `test_allow_coverage.py:28` EXEMPT key, `migrate-state.sh` header all exist as described. `test_state_clone_migration.py` only uses stubs named `init-state`, so it is unaffected.
- Behavior matches the `.sh`: exit 1 on unbound `$1`, 128 on failed rev-parse, exclude written before the worktree/exists checks, `.gitignore` bytes, tracking config, clone commands.
- Invariants: the "State upgrades" entry already lists `scripts/init-state.py` in Paths. Risk `standard` is right (not a `criticalPaths` entry).
- Coordination with ENG-296 on the `worktree:` line matches its ticket (line 39 and criterion).
- Docs: the search of origin/main finds `commands/init.md` only, plus `code-repo.sh` and `migrate-state.sh` headers, which the ticket handles or excludes.
- No open questions, no unverified-assumption gap, no rule exceptions, and `On merge: none` is right.

## Notes
- Criterion 12 ends with a stray space before the period ("pass .").
- Items 1 and 2 rely on ENG-269's header edit to `init-state.sh`; if ENG-269 lands without it, the docstring rule (names `init-state.py` and no `init-state.sh`) still holds, so no change is needed.

## Spec gaps
- Scope item 1 (legacy-worktree case) and Acceptance criterion 4 - both say the worktree case "changes nothing else" / "changes nothing", but the script appends the `.git/info/exclude` entry before the `.git` file check, so a state dir inside the repo is excluded even in the worktree case, and a model state predicate reads that file, so an implementer must guess whether the port keeps or drops the write - in item 1's worktree bullet and criterion 4, say the exclude entry is still added (once) before the `worktree:` line and nothing else changes, and add "worktree state dir inside the repo gets the exclude entry" to the model's exclude case [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
