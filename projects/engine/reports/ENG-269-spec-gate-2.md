# ENG-269 spec-gate report 2

Ticket: projects/engine/tickets/ENG-269-port-code-repo.md. Read at origin/main (fetched). ENG-264, 265, 266, 267, 268 are all integrated, so no dependency tip was needed. No scratch checkout was made. The `.sh` was run from a `git show` copy in `$TMPDIR`.

Lint: no errors. Warnings:
- `code-repo.py` is the new file, which is fine.
- The sibling-overlap warnings are on hub files, or on tickets that port a caller after this one (ENG-286, 289, 293, 294, 295, 296, 304, all of which depend on this ticket). ENG-292, 297, 299, 300, 301, 302, 305, 306, 307 and 312 overlap on call-line or doc edits. They are mechanical rebase conflicts, not throwaway work.

## Findings

**The ticket's "`.sh` quirk" is wrong against the base.** Scope item 1 (fifth and sixth bullets), Scope item 3's BACKLOG follow-up, and Acceptance criteria 1 and 3 all say this: for a path outside a git repo or a missing path, the script prints `.` on stdout and exits 0, and its header documents no exit code. I ran `scripts/code-repo.sh` from origin/main:
- Outside a repo and for `/nonexistent`, it printed only git's `fatal:` text on stderr and exited **128**. Stdout was empty.
- The reason is that under `set -euo pipefail` the failed `common=$(git rev-parse ...)` assignment aborts the script before `dirname` runs.
- The header says so: `# Exit 128: the path is outside any git repo or does not exist, with no code-factory.repo config; git's fatal text is on stderr and stdout is empty.`
- The existing `tests/acceptance/test_code_repo.py` asserts exactly this: stdout empty, `fatal:` on stderr, non-zero exit, and the header's exit code equals the real one.

An implementer who follows the ticket would write a model that fails on the live `.sh`, which contradicts criterion 1. Or they would port a `.` and exit-0 behavior that changes what callers see. Those callers treat the failure as an error: `lock.sh`, `upgrade-plan.sh` (`if ! repo=$(...)`), `locate.sh`, `link.py` raising `Exit`, and `reconcile.py` raising `ReadFailed`. The model's `exits` must hold 128, not 0. There is no `.` quirk to log, so the BACKLOG follow-up item is invalid.

**`tests/acceptance/test_code_repo.py` is not mentioned.** It runs `scripts/code-repo.sh` directly. It reads the `.sh` header by splitting on `set -euo`. It asserts a `reconcile raised ReadFailed code-repo.sh: ` prefix at line 97. The ticket names only `test_checkout.py` and `test_upgrade_plan.py` as examples. The model test also overlaps this file's cases, and the ticket does not say whether the file is kept, merged, or retargeted.

## Notes (non-blocking)
- Tests that name `code-repo.sh` as a file and are not in Scope's "as examples" list. The Scope rule covers them, but the implementer should know the full set:
  - `tests/acceptance/test_drive_end_sweep.py:205`
  - `tests/acceptance/test_drive_loop.py:1988` (`LITERAL`) and `:2041`
  - `tests/acceptance/test_take_request.py:96`
  - `tests/acceptance/test_python_allow_rules_migration.py:16` (`COPIED`) and `:330` (the "no code-repo script" row)
  - `bot/tests/test_discord.py:48-53`
  - `tests/acceptance/test_allow_coverage.py:111-180`, which Scope already handles: the synthetic lint inputs stay as they are, and the line 176-180 test asserts the real `.sh` allow rule path.
- Run that last `test_allow_coverage.py` test (lines 176-180) at the new base. It asserts a rule of the form `bash <root>/scripts/code-repo.sh *`, and ENG-267 may have changed it. The ticket says only that the plugin-wide test stays green.
- ENG-312 (ready, no dependency) documents `code-repo.sh` in `docs/guide.md`, so the "no statement names `code-repo.sh`" criterion depends on its merge order. Its text avoids the extension, so it should be fine either way.
- Callers other than `lock.sh` are listed correctly. `link.py`, `reconcile.py`, `run-pass.py` and `hooks/register.ts` already use `script_cmd`, which I confirmed at the base. The drive-loop `plugin_files` list is at line 156, and the `reconcile.py` message is at line 181.
- Risk `high` is right: the `lock.sh` call line is a `criticalPaths` entry with no `symbols`. Item 16: the hotspot is the lock acquire path resolving the repo. Criterion 6 gives it a test that fails when the call line still names the `.sh`, which is enough.

## Spec gaps
- Scope item 1 (fifth and sixth bullets), Scope item 3 BACKLOG follow-up, and Acceptance criteria 1 and 3 - they describe a `.` on stdout and exit 0 for a path outside a git repo or a missing path; the base prints nothing, writes git's `fatal:` text on stderr, and exits 128, and the header documents `Exit 128`. The implementer would model and port behavior the live `.sh` does not have, and criterion 1 could not pass. Fix: rewrite the case as "prints nothing on stdout, git's `fatal:` text on stderr, exits 128". Change the `exits` bullet so the model's `exits` holds 128 (the header's documented code). Drop the "`.` quirk" wording and the BACKLOG `[follow-up ENG-269]` item. Change criterion 3 so the failing-port case is a port that prints a line or exits 0. State that the port's docstring keeps the `Exit 128:` line. [mechanical]
- Scope item 3 (Tests) - `tests/acceptance/test_code_repo.py` is neither listed nor given a disposition. It runs the `.sh`, reads its header with `split("set -euo")`, and asserts the `code-repo.sh: ` ReadFailed prefix at line 97. Fix: add the file to the Scope item 3 Tests list. Its `SCRIPT` and run path become `code-repo.py`. `header_exit_code` reads the docstring instead of splitting on `set -euo`, with the same assertion that the header's exit code equals the real one. The line 97 prefix becomes `code-repo.py: `. Say that the file stays alongside the model test. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
