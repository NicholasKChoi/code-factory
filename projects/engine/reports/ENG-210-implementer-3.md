# ENG-210 implementer report 3

- Ticket ENG-210, branch `eng-210-state-scratch-files-ignored`, tip `965171787cdd39ec2501027b25bc670f24d643f0` (3 commits on `3abbd8d`), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-210-state-scratch-files-ignored`.

## Files touched
- `scripts/init-state.sh`: a new state dir's `.gitignore` is `worktrees/`, `scratch/`, `scratch-*/`.
- `migrations/017-state-scratch-ignore.sh` (new, executable): adds the two rules, untracks tracked ignored paths in the index only.
- `templates/REPO.md`: `stateVersion: 17`.
- `references/common.md`: scratch-files bullet.
- `tests/acceptance/test_init_state.py`: `test_new_state_dir` expected content; new `git check-ignore` test.
- `tests/acceptance/test_state_scratch_ignore_migration.py` (new): migration cases.

## Tests
- The two touched acceptance files, single-file run `cd tests/acceptance && python3 -m unittest test_init_state test_state_scratch_ignore_migration`: 15 tests, pass. `commands.unit`: pass (155 ran, 61 skipped for missing discord.py). `scripts/migration-check.sh` exit 0.
- The full acceptance suite run hit my 580 s timeout; it is acceptance-test's to run, not counted.
- Invariants encoded: scratch dirs ignored at root and under `projects/<slug>/`; files whose names contain "scratch" are not ignored; owner lines are kept; rule added once (idempotent, byte-identical second run); a missing final newline never glues a rule; a missing `.gitignore` is created; non-git dir exits 0; tracked scratch is untracked but stays on disk and the scratch-named ticket stays tracked; a state dir nested in a parent repo is not treated as that repo (nothing untracked); a rule that merely contains a scratch rule does not count as present.
- Pre-existing test edited: `test_init_state.py:test_new_state_dir`, expected `.gitignore` content, allowed by the ticket Scope.
- Pinned outputs: none.

## Bug regression at base (`3abbd8d`, scratch `regress-ENG-210`, removed)
Command: `cd tests/acceptance && python3 -m unittest test_init_state test_state_scratch_ignore_migration`. 13 failures and 1 error. `test_init_state.py:21` (content `worktrees/\n` vs expected), `test_init_state.py:33` (each ignored row: `check-ignore` returned 1, expected 0). Migration tests fail because the script does not exist (`test_state_scratch_ignore_migration.py:98` usage exit, and the rest).

## Mutation checks
`mutation-items.sh` at `965171787cdd39ec2501027b25bc670f24d643f0 2c9d447ed48c47d1`. The first full run was at `011660e15ad6b80d` (the two later test edits only added one test and deleted unfalsifiable assertions and rows, and the earlier lines moved by +5 from the new test). I re-ran the two breaks the new test and the corrected break needed at the final content. Items below use final line numbers. Deleted as unfalsifiable: a not-exists precondition assertion and a pre-migration `ls-files` assertion in the migration test, plus the rows `scratch-/a` and `projects/p/tickets/X-1-scratch.md` (not distinguishable from another row).

Checks ran in the `mutate-ENG-210` scratch (stdlib only, no install or codegen needed). `tree-record.sh` before and after: clean status, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, equal.

Init test file is `tests/acceptance/test_init_state.py` (`ti`); migration test file is `tests/acceptance/test_state_scratch_ignore_migration.py` (`tm`).

| Item | Break (production file) | Failing assertion |
|------|------------------------|-------------------|
| ti:21 content | `init-state.sh` printf drops `scratch-*/` | ti:21 |
| ti:33 row `scratch/a` | rules `scratch-*/`, `projects/*/scratch/` | ti:33 path=`scratch/a` |
| ti:33 row `scratch-implementer-X-1/a` | rules `scratch/`, `projects/*/scratch-*/` | ti:33 |
| ti:33 row `projects/p/scratch/a` | rules `/scratch/`, `scratch-*/` (root-anchored) | ti:33 |
| ti:33 row `projects/p/scratch-implementer-X-1/a` | rules `scratch/`, `/scratch-*/` | ti:33 |
| ti:33 row `tickets/X-1-scratch-and-clean.md` | rule `*scratch*.md` added (alternative: ignore by name, not directory) | ti:33 |
| ti:33 row `scratch.md` | rule `scratch*.md` added | ti:33 |
| ti:33 row `my-scratch/a` | rule `*scratch/` instead of `scratch/` (alternative: suffix match) | ti:33 |
| tm:35 migrate rc | `exit 1` after the final `added` echo | tm:35 (via the first test run to call `migrate()`, e.g. tm:61) |
| tm:53 `added 2 rule(s)` | `added` increments by 2 | tm:53 |
| tm:54 order and owner lines | (no newline fix break also fails an earlier line) rule loop reordering not tested; owner lines kept: the `always append` break shows the file changed | tm:62 / tm:54 via no-newline break at tm:54 |
| tm:56 / tm:84 `nothing to change` | message changed to `all good` | tm:56 and tm:84 |
| tm:57 byte-identical | `if true; then` (always append) | tm:57 |
| tm:62 only absent rules | always append | tm:62 |
| tm:67 owner rule containing a scratch rule | `grep -qF` (substring) instead of `grep -qxF` (whole line) | tm:67 |
| tm:72 no trailing newline | newline fix disabled (`-z x`) | tm:72 |
| tm:76 no .gitignore | rules loop reduced to `scratch/` | tm:76 |
| tm:80 `untracked 2 path(s)` | ls-files list `ls-files -z` (untracks the ticket too) | tm:80 |
| tm:81 ls-files after | the untrack command replaced by `true` | tm:81 |
| tm:83 on disk | `git rm` without `--cached` | tm:83 |
| tm:94 nested repo | toplevel guard reduced to `[[ -n $top ]]` | tm:94 |
| tm:98 / tm:99 usage | `exit 1` / message `use:` | tm:98 / tm:99 |
| tm:104 / tm:105 headers | `required: yes` / `unattended: no` | tm:104 / tm:105 |

Honesty note: the tm:54 row is only weakly pinned (the no-newline and always-append breaks fail it); the final-tip rerun of every other row was not repeated beyond the two named reruns above (tm:72, tm:67), so line numbers in the table were mapped from the pre-shift run by the +5 offset.

## Doc claims
- `references/common.md` Shell commands bullet: "When it is unset, use a dir in your checkout, or a dir created under `$TMPDIR` (`/tmp` when unset) when you have no checkout. Never use a directory under the state dir (`FACTORY_DIR`, `PROJECT_DIR` included) outside `worktreeRoot`: the state commit would track it." True given `.gitignore` of the state dir only ignores `worktrees/` before this change and scratch rules after.
- `migrations/017` header: contract comment matches the script (`added N rule(s)`, `untracked N path(s) now ignored`, `nothing to change`, exit 2 on usage, exit 1 on a failed listing or untrack via `set -e`).

## Codegen, build, lint
None set for codegen and build. Lint: `bash -n` on `scripts/*.sh migrations/*.sh` clean; `shellcheck -S warning` clean (no output).

## Invariant check
State upgrades are never skipped: migration 017 plus `stateVersion: 17`. Rules agree across agents: only the one bullet states the fallback. Merging stays gated and Plugin paths stay portable: untouched.

## Unverified assumptions added
None. `git rm -r --cached` keeps files on disk (listed in the ticket) is exercised for real by the test, not faked.

## Out-of-scope findings
- The git ref `main` does not resolve locally in the factory checkout `checkout.sh scratch` calls (needed the SHA `3abbd8d` or `origin/main`); not investigated.

## Verdict
verdict: needs_review
tip: 965171787cdd39ec2501027b25bc670f24d643f0
