# ENG-005 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main plus the ticket, design/M1.md, ENG-003/004/006 tickets. ENG-003 is `draft` with no branch, so `checkout.sh` helper names cannot be spot-checked; the ticket says so and does not fix them. `scripts/migrate-state.sh`, `scripts/allow.sh`, `scripts/state-version.sh`, `scripts/code-repo.sh`, `migrations/001-state-clone.sh`, and `commands/upgrade.md` were read and match what the ticket cites (mountinfo field 5 with `\040`, `normal-shell:` exit 3, clone `--no-checkout --single-branch -b`, allow.sh dedupe). No existing test under `bot/tests` depends on `stateVersion`, `worktreeRoot`, `allow.sh`, `state-version.sh`, or any migration (grepped). No `tests/` dir exists on main yet (ENG-001 adds it).

## Gaps

1. Acceptance criteria (last criterion but one) - `bash -n scripts/checkout.sh migrations/005-task-clones.sh` is wrong as written: `bash -n a b` syntax-checks only `a` and passes `b` as an argument. The migration would go unchecked, so the criterion passes when the migration has a syntax error. Proposed fix: replace the command with "`commands.lint` passes" (its loop checks every `scripts/*.sh` and `migrations/*.sh`), or name two separate `bash -n` runs.

2. Acceptance criteria (stateVersion criterion) - "at `stateVersion` 5 the REPO.md template reports current" and `stateVersion: 5` pinned in tests go stale as soon as a later migration (006) lands: `state-version.sh` then reports behind at 5. Also "at stateVersion 4 lists `005-task-clones.sh required`" must be a "contains" check, since later migrations add lines. Proposed fix: the rule is "the template's `stateVersion` equals the highest `NNN-` migration number, and `state-version.sh` on a copy of the template REPO.md exits 0". Keep a separate check that `005-task-clones.sh` is listed `required` when `stateVersion` is set to 4 (contains, not equals the whole output).

3. Scope item 3 / criteria for the migration - what happens to `allow.sh`'s own stdout (`<path>: added N rule(s)` and one line per rule) is unstated. Item 3 says convert's output is passed through and "nothing is printed about it" only for the not-opted-in case; the criterion "a run that converts prints the `converted` line" and "stdout carries only the contracted lines" (usage criterion, for `convert`) leave an implementer guessing whether the migration shows, suppresses, or forwards it. Proposed fix: state one rule (for example "when opted in, `allow.sh`'s stdout is passed through unchanged before convert's output; on failure its stderr goes to stderr") and let the criteria assert that.

4. Scope item 1 - header "exit codes (0, 1, 3 meaning normal-shell)" omits exit 2, which the same item and the usage criterion require (no/wrong arguments, no `REPO.md`), and the design's header lists exit 2. Proposed fix: say the header lists 0, 1, 2, 3 for `convert`.

## Notes (non-blocking)

- Scope item 1 says `convert` reuses ENG-003's `.tmp-*` handling, but `convert` uses `<worktree>/.cf-convert.XXXXXX` and a single-branch clone, so neither the tmp helper nor the clone helper applies. Reword to "config table, origin URL, and origin-ref fallback helpers" so the implementer does not bend `.tmp-*` handling.
- No-origin case for `convert` is not in the criteria; the design's general rule (exit 1, `no origin remote in <code repo>`) applies. A one-line criterion would pin it.
- Detached legacy worktrees are `rm -rf`'d with no dirty-tree guard (design decision, "an old scratch"). A detached worktree holding uncommitted work is lost; the design accepts it, but the header should say `removed` deletes the directory.
- Starting-state facts checked: `templates/REPO.md` line 9 `stateVersion: 4` and line 11 comment "task worktrees, relative to the state dir (gitignored there)" match the ticket. ENG-006 explicitly leaves `templates/REPO.md` to this ticket, so there is no overlap. ENG-004 also edits `checkout.sh` header and dispatch; the ticket already notes the rebase.
- Risk `high`, invariants, diagrams, Depends-on, On merge `none`, unverified assumptions, size (~170 LOC), open questions (none), and the existing-tests rule are in order.
