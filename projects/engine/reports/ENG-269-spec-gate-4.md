# ENG-269 spec-gate report 4

Ticket: projects/engine/tickets/ENG-269-port-code-repo.md (re-spec 1 applied). Read at origin/main after fetch. ENG-264, 265, 266, 267 and 268 are integrated, so I needed no dependency tip or scratch checkout. I did not run the model test or the acceptance suite.

Lint: five errors, all `path: code-repo.py does not exist at origin/main` at ticket lines 32, 33, 34 and 36. Scope item 2 marks the file "(new file)", but those later lines name it without saying so. The sibling-overlap warnings are hub-file overlaps (`commands/upgrade.md`, `commands/manage.md`, `scripts/run-pass.py`, `tests/acceptance/test_allow_coverage.py`, `test_drive_loop.py`). They are mechanical rebase conflicts, not throwaway work, so I did not judge them to be gaps. The ports that call or delete the same lines (ENG-283, 286, 289, 293, 294, 295, 304, 308, 309) already depend on ENG-269.

## Findings

- Both re-spec 1 gaps are closed:
  - The `.sh` prints nothing on stdout, writes git's `fatal:` text to stderr, and exits 128 for a path outside a repo. I confirmed that in the base script text, whose header has the `Exit 128:` line and whose `set -euo pipefail` aborts the failed `rev-parse` assignment.
  - `tests/acceptance/test_code_repo.py` now has a disposition.
- Grep for `code-repo.sh` at origin/main (excluding `migrations/`) finds exactly the sites Scope lists. They are:
  - the four prompt files, namely `agents/spec-gate.md`, `agents/ticket.md`, `commands/manage.md` and `commands/upgrade.md`;
  - `scripts/checkout.sh`, `discovery.sh`, `drive-loop.sh` (lines 83, 156 and 214), `lock.sh`, `locate.sh`, `pull-main.sh`, `upgrade-plan.sh`, `init-state.sh`, `reconcile.py` (lines 21, 67 and 181) and `run-pass.py:42`;
  - the tests, namely `test_allow_coverage.py`, `test_checkout.py`, `test_code_repo.py`, `test_drive_end_sweep.py`, `test_drive_loop.py`, `test_python_allow_rules_migration.py`, `test_take_request.py`, `test_upgrade_plan.py` and `bot/tests/test_discord.py`.
- No other file names `code-repo.sh`:
  - Nothing in `docs/`, `templates/`, `README.md`, `references/`, `pipelines/` or `bot/` (non-test) names it.
  - `link.py`, `reconcile.py`, `run-pass.py` and `hooks/register.ts` already go through `script_cmd` or `self.script`.
  - The only reader of the `code-repo.sh: ` message is `test_code_repo.py:97`, which the ticket covers.
- `ModelCase` and `load_model` exist in `tests/acceptance/modelcheck.py`. `models/` holds `allow.json` as the exemplar. `modelcheck.py` already lists `code-repo` as a script name.
- Risk `high` is right: the `lock.sh` call line is a `criticalPaths` entry with no `symbols`. Criterion 6 gives that call line a test that fails when it still names the `.sh`, which covers the item 16 hotspot.
- Unverified assumptions are listed. The ticket adds no exception clause and no new input validation. `On merge: none` is right, because the port adds no command, harness or design doc.

## Notes (non-blocking)

- `test_allow_coverage.py:180` builds a `bash <root>/scripts/code-repo.sh *` rule from the real plugin root. With the `.sh` deleted and the `.py` rule always emitted, that test may fail. Scope says to edit it only if it fails, which is enough.

## Spec gaps
- Scope items 3 and 4 - the `ticket-lint.py` "path does not exist at origin/main" error fires at ticket lines 32, 33, 34 and 36, where `code-repo.py` is named as a call target without saying it is new. The error is a false positive about intent, but lint treats it as a gap, and the next lint run fails the same way. Fix: at each of those four lines, mark `scripts/code-repo.py` as the new file created in Scope item 2, for example by writing "the new `scripts/code-repo.py` (Scope item 2)" at its first mention on each line. It needs no decision on behavior. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
