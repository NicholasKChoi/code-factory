# Tech-lead gate: batch ENG-267-ENG-267

## Decision

No blockers and no untested hotspots, so I opened the draft PR.

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/356, base `main`, new, head e2a4dc832a7f967c395330cfce457f6bb55033f1

### Merge risk
**high** - security-relevant code: it writes the permission allow rules every headless pass relies on, and it now pre-allows a `python3` rule for each script, so a revert does not remove rules already written to owners' settings files.

### Review focus
- [`scripts/allow.py:107-113`](https://github.com/NicholasKChoi/code-factory/pull/356/files#diff-b901a8c8532995afde43db3643858e4443e6621a1dbf6879819e4c317d482c21R107-R113) - a wrong `.sh` existence check or a missing `RENAMES` lookup drops the `bash` rule of a live `.sh` or names `run.py`, so every headless call of that script is denied mid-drive - check that each archived rule keeps its `bash` counterpart while the `.sh` exists and that the `python3` name follows `RENAMES` - pinned by [`tests/acceptance/test_allow.py`: test_every_archived_rule_has_its_counterparts_and_nothing_else_is_printed, test_a_bash_rule_is_printed_only_while_its_sh_exists](https://github.com/NicholasKChoi/code-factory/pull/356/files#diff-02b997c7efb747372f317883a6426e10769f983b844b6210bbefb9c9b4bab491R244-R266)
- [`migrations/005-task-clones.sh:17-49`](https://github.com/NicholasKChoi/code-factory/pull/356/files#diff-e4bf02d55527dd3a0870f60586e24080bc229a79c78b1b3c1261dfaa8b8ac4ccR17-R49) - if the resolver falls through to the `.sh` after a failing `.py`, or the exit code is lost, an upgrade reruns allow twice or hides `checkout.sh convert`'s exit 3 handoff - check the if/else form, the `cleanup:` text, and that `exec` keeps convert's code - pinned by [`tests/acceptance/test_task_clones_migration.py`: test_each_call_runs_the_form_that_exists_and_the_py_wins, test_a_failing_allow_py_runs_no_sh_and_its_cleanup_names_the_py](https://github.com/NicholasKChoi/code-factory/pull/356/files#diff-c87fc19c980145db1e460c8c4b13ef21b3976a359175147bda24f20df17c3e5bR826-R848)
- [`scripts/allow.py:125-172`](https://github.com/NicholasKChoi/code-factory/pull/356/files#diff-b901a8c8532995afde43db3643858e4443e6621a1dbf6879819e4c317d482c21R125-R172) - a merge that drops or reorders existing entries, or writes before the type check, corrupts the owner's settings file - check that validation runs before any write and that the write goes through `.tmp` and `os.replace` - pinned by [`tests/acceptance/test_allow.py`: test_merge_keeps_existing_entries_adds_both_forms_and_a_rerun_is_byte_identical, test_wrong_typed_sandbox_value_exits_1_with_no_stdout](https://github.com/NicholasKChoi/code-factory/pull/356/files#diff-02b997c7efb747372f317883a6426e10769f983b844b6210bbefb9c9b4bab491R287-R324)

## What I reviewed

- Commit range `7394354966d968f245c2a1d55e315537588ea7e6...e2a4dc832a7f967c395330cfce457f6bb55033f1` (5 commits), 27 files.
- Non-test changes: +253/-204 lines, of which 168 deletions are the removed `scripts/allow.sh`.
- Tests and the model JSON: +552/-32.
- I read in full: `scripts/allow.py` against the base `scripts/allow.sh`, the resolvers in migrations 001 and 005, the drive-loop stop line, and the prompt and doc edits.
- I read the assertions of the pinning tests.
- The model's `origin.commit` equals the current base tip.

## Stack check

- One member, based on `main`, holding only its own commits.
- Its dependencies ENG-264, ENG-265, and ENG-266 are integrated, so the stack footer lists only #356.

## Non-blocking notes

- **New python3 rules flagged as missing on upgrade.** Owners' settings files lack the new `python3` rules until `allow.py` is rerun. Until then, upgrade.md's Permissions check (which reads `allow.py --with-prs --print`) will list each of them as missing and print the `allow.py` command. That is the intended one-time owner step; the planned migration 020 (ENG-268) automates it.
- **Pre-allowed rules for files that do not exist yet.** `python3 <scripts>/<name>.py *` rules are written for scripts that have no `.py` yet. This adds no new capability: anyone who can write a file into the plugin scripts dir could already replace the live `.sh` that a `bash` rule allows.
- **Unchanged quirk in 001.** `cd "$(code-repo ...)"` in migration 001 still does not abort under `set -e` when code-repo fails (the command substitution sits inside an argument). The base behaves the same way, and the change is out of scope.
- **Unset `HOME`.** `allow.py --user` with `HOME` unset raises a Python `KeyError` traceback instead of a short message. No production caller runs it without `HOME`.
- **Attribution line placement.** I put the attribution line just before the `cf-stack` marker, so the stack footer stays at the end of the body.

## Verdict
verdict: OPENED
pr: ENG-267 356 e2a4dc832a7f967c395330cfce457f6bb55033f1 new
