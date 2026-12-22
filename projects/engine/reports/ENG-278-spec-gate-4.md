# ENG-278 spec gate (run 4)

Read at origin/main. Lint (`ticket-lint.py`) printed no errors, only `sibling-overlap` warnings.

## Checks

- Grounded scope: `scripts/stale-body.sh` (header, `usage`, `case` matrix, heredoc), `automerge.py` `stale_body` messages, `test_automerge.py` (`STALE_STUB` at line 259, detail row at 265), and `test_stale_body.py` (`StaleBodyCase.sb` at line 52) all exist as described. `fixture.py` `run` picks the interpreter by extension, so the `.py` swap works. `plugin.script_cmd` already prefers the `.py`.
- Sites naming `stale-body.sh` (grep of origin/main): `commands/manage.md`, `commands/upgrade.md:67`, `references/manage/{drive,merge,prs}.md`, `scripts/{automerge,gate,run-pass}.py`, `scripts/merge.sh`. No match in `docs/`, `README.md`, `agents/`, `pipelines/`, `templates/`, or `migrations/`. Every site is in Scope under its every-site rule. In tests only `test_stale_body.py` and `test_automerge.py` match.
- `check:[4-9] | check:[1-9][0-9]` cap, the `open:2|3` form, and the usage text: the ticket states them correctly.
- Parsers of the decline detail (`declines.py`, `next.py`) treat it as opaque, as the ticket says.
- Risk `standard`: `stale-body.sh` is not on `criticalPaths` and no strong-model trigger applies. Item 16 does not apply. Item 17: no exception clauses. Item 12: no new input schema.
- Unverified assumptions are listed. Open questions: none. On merge: `none`.

## Notes (non-blocking)

- The TASK-GRAPH row for ENG-278 lists Depends `ENG-264,ENG-266,ENG-268` but the ticket adds ENG-270. The manager should sync the row. The ticket is correct as the source.
- Sibling-overlap warnings (ENG-269, 271, 272 on `manage.md`, `upgrade.md`, `drive.md`, `run-pass.py`): each ticket edits different lines, such as its own script's call lines and allow-list entry. They can run in parallel with only textual rebase conflicts.
- Criterion 6's decline-detail test with an old `.sh` detail passes at the base, because the parsers read the detail as opaque text. It guards against a regression and cannot fail now. It stays as a guard, but it does not prove the rename.
- The shell's PR and exit-code patterns use bash `=~ ^...$`. Python should use `re.fullmatch`, because `re.match` with `$` accepts a trailing newline. The model could include a trailing-newline PR input as base behavior.

## Verdict
verdict: READY
