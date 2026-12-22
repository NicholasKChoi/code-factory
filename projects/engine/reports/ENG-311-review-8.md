# ENG-311 review 8

Branch `eng-311-code-repo-fails`, tip `e69e4a6b09775aff62b39d105bdc72ec47407aec`, base `origin/main` (7394354). Full review after Rework 1 (review 6 bounced ef3a335; rework report `reports/ENG-311-implementer-7.md`). Scratch `review-eng-311-code-repo-fails`.

## Blocking findings

None.

## Rework 1 Required fixes

1. `bot/tests/test_discord.py:743`: landed. `RequestLoopTest.setUp` (:745-746) now creates `<self.dir>/state` and runs `git init -q` on it. The edit is setup only, and every project `board()` builds lives under `<self.dir>/state/projects/` (:806). discord.py is not installed here, so I ran the three named tests with a `MagicMock` standing in for the `discord` package (`/tmp/claude/review-ENG-311/stubrun.py`):
   - At the tip, all 3 tests pass.
   - With `bot/tests/test_discord.py` taken from ef3a335, every subTest fails with `AssertionError: 128 != 0 : fatal: not a git repository` at `self.lock` (:1014).

   So the setup edit is what keeps them green. A grep of `bot/tests/` for real `lock.sh`, `locate.sh`, `discovery.sh`, `drive-loop.sh`, `link.py`, or `reconcile` callers found nothing else at risk:
   - `lock.sh` calls `code-repo.sh` only for `acquire` with a path (`scripts/lock.sh:186-187`).
   - The bot calls only `status` and `yield-requested` (`bot/run.py:209`, `:220`).
   - `self.lock` (real `acquire`) is used only in `RequestLoopTest`.
   - `test_sync.py`'s `reconcile` hits are `Sync.reconcile`, which is unrelated.
2. `tests/acceptance/test_code_repo.py:56`, `:61`, `:67`: landed. The four claim rows in implementer-7's Mutation checks match the direction. Each failing line is the item's own assertion (:59, :65, :75 twice). The test file and `scripts/code-repo.sh` have not changed since ef3a335, so the lines and breaks are still current.

## Acceptance criteria

1. **pass**: for a path outside any repo and for a nonexistent path, the script prints empty stdout and `fatal:` on stderr and exits non-zero, and this fails at base.
   - `test_code_repo.py:48` covers both paths as subTests.
   - The base record (implementer-5) fails at :52 with `'.\n' != ''`.
2. **pass**: config wins over the common-dir parent. The test is at `:61`, and removing the config lookup (the rejected alternative) fails :65.
3. **pass**: a main checkout, a linked worktree, and a subdirectory all print the main checkout. The test is at `:67`, and the `repo=$PWD` and `--show-toplevel` breaks fail :75.
4. **pass**: `scripts/code-repo.sh:7` reads `# Exit 128: ...`, above `set -euo pipefail`. `:56` parses it and compares it with the failing run's code.
5. **pass**: the callers fail with the real script.
   - `locate.sh` is tested at `:79`, `allow.sh` at `:84`, and `link`/`reconcile` at `:89`.
   - Each fails at base per implementer-5's rows.
6. **pass**: setup-only edits to pre-existing tests, all listed:
   - `test_drive_end.py:442`
   - `test_drive_end_sweep.py:212-213`
   - `test_take_request.py:102-103`
   - `bot/tests/test_discord.py:745-746`

   The `RequestLoopTest` tests now pass (stub run above). No assertion changed.
7. **pass**: `bash -n` and `shellcheck -S warning` pass on `scripts/code-repo.sh`. I ran the full `commands.lint` in the scratch with shellcheck present at `/usr/bin/shellcheck`, and it passed.
8. **pass**: no INVARIANTS.md regressions (below).

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. No `gh pr` call was added.
- **No owner answer is lost** (`bot/**`): holds. The only `bot/**` change is test setup; no bot code changed.
- **State upgrades are never skipped**: not touched. No template, migration, or state-script path changed.
- **Rules agree across agents** and **Plugin paths stay portable**: not touched. No agents, commands, pipelines, or references changed.

## Ticket type: Bug

- The regression record is in implementer-5: the base fails on the assertion that names the bug (:52).
- The fix lands at the cause the Context names: the nested substitution is split into `common=` and `repo=$(dirname "$common")` (`scripts/code-repo.sh:13-14`).

## Mutation check

- I ran `mutation-items.sh check <task checkout> origin/main reports/ENG-311-implementer-5.md reports/ENG-311-implementer-7.md`. It printed nothing: every item has an item row with a failing line, and the hash is current. No acceptance-test report exists, so I passed no `--skip-hash` or `--skip-item`.
- Claim rows for `:48`, `:79`, `:84` and `:89` are in implementer-5, and those for `:56`, `:61` and `:67` are in implementer-7.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `bot/tests/test_discord.py:745`: the `os.mkdir` is redundant, because `git init <dir>` creates the directory. It is harmless.
- `scripts/code-repo.sh:7` is still 149 characters long. Sibling headers wrap at about 100. A `#   ` continuation line would keep the `^# Exit (\d+):` parse working. (This was already noted in review 6.)
- `migrations/001-state-clone.sh:12` is an unlisted caller. Its behavior is unchanged in effect, as review 6 noted.

## Coverage

- **Reviewed:** the whole diff `origin/main...HEAD`:
  - `scripts/code-repo.sh`
  - `tests/acceptance/test_code_repo.py`
  - the setup edits in `test_drive_end.py`, `test_drive_end_sweep.py`, `test_take_request.py` and `bot/tests/test_discord.py`
- **Callers checked:** `scripts/lock.sh` (acquire path) and `bot/run.py` (`lock_sh` uses).
- **Commands run:**
  - `commands.lint` passed.
  - `commands.unit` ran 163 tests: OK, with 66 skipped because discord.py is absent.
  - The three `RequestLoopTest` tests ran under a discord stub, at the tip and with ef3a335's setup.
- **REPO.md Review checklist:** Every diff and Scripts sections applied. There is no REPO.md field or state format change and no destructive step. The Bot and Hook checklist items do not apply to a test-setup-only change.
- **Not run:** no UI inspection (no UI in the diff, and `commands.preview` is empty). LSP was not used. No acceptance suite run (that belongs to acceptance-test).

## Verdict
verdict: APPROVE
tip: e69e4a6b09775aff62b39d105bdc72ec47407aec
