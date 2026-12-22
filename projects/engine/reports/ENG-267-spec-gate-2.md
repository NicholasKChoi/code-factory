# ENG-267 spec-gate, round 2

Read at `origin/main`. ENG-266 is `needs_review`, so I also read its tip in
`worktrees/eng-266-drive-loop-plugin-updated`. It still names `allow.sh` at the same two drive-loop
sites (header comment, proxy-refused `printf`). Its line numbers move, and Scope names lines by
content, not number. `ticket-lint` gave 0 errors and 1 warning, judged below.

## Notes

- Scope item 2 calls the resolver module "a new file at this base". `scripts/plugin.py` with
  `RENAMES = {"run": "run-command"}` and `script_cmd` is already on `origin/main` (ENG-265 is integrated).
  The wording is stale but harmless: the implementer imports the existing file.
- The `ticket-lint` warning (review-only) is on criterion 68. That criterion covers prompt and doc text
  (the `allow.sh` name in `commands/`, `agents/`, `references/`, `docs/`, and `README.md`, plus the
  accuracy of the "rule `allow` would write" definitions). No test can run text, so reviewer confirmation
  is allowed. The runnable parts of the change each have a test criterion.
- Existing tests that depend on the change are all covered by Scope's "every test that runs
  `scripts/allow.sh`" rule. My grep of `origin/main` for `allow.sh` found these test sites:
  - `test_allow.py`
  - `test_allow_coverage.py` (`EXEMPT` key and `printed`)
  - `test_checkout.py` (2077-2114)
  - `test_checks_evidence.py`
  - `test_drive_loop.py:983`
  - `test_link.py`
  - `test_merge_message.py`
  - `test_pass_context.py`
  - `test_retro_gather.py`
  - `test_simplify_proof.py`
  - `test_task_clones_migration.py:780`
  - `test_upgrade_plan.py`
  - `test_verdict.py`
  - `test_ticket_lint_siblings.py`: uses `allow.sh` only as a sample file name, so it needs no change.
- `test_task_clones_migration.py:779` stubs `python3` with `(( $# > 2 )) && exit 1`. Scope already notes this
  setup changes, because `python3 allow.py <code>` has only 2 arguments and no longer fails.
- Docs and comments naming `allow.sh` match Scope's list exactly: `init.md` 179/203, `manage.md`
  38/52/57/58/63/65/67, `upgrade.md` 35/37/44/46/48/52, `retro.md` 31/72, `common.md` 63, `guide.md` 313,
  and the two `drive-loop.sh` sites. No other stale doc found.
- Risk `high` is right: `migrations/**` and `scripts/**` are touched, and the 005 failure semantics are a
  hotspot. Each hotspot has a failing test criterion:
  - the `.py` is not retried with the `.sh`
  - 005 keeps its `cleanup:` line
  - existing rules are never edited
  - a wrong-typed `sandbox` leaves the file untouched
  - a test fails while `allow.sh` exists
- INVARIANTS names match the entries and their `Paths:`. The Contracts match `design/M7.md` Allow rules and
  Migrations. The only departure is that the design sketches a two-line resolver using
  `[ -e ] && python3 || bash`. The ticket deliberately requires if/else so a failing `.py` is not retried
  with the `.sh`, which is the safer reading of the design's own "keep `set -e` semantics".
- Input validation (item 12): `allow.py` hand-checks only the types of three `sandbox` keys, as the base
  does. It defines no structure of its own, so the schema-library rule does not apply.

No gaps.

## Verdict
verdict: READY
