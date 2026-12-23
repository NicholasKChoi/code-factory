# ENG-276 spec-gate 8 (re-spec 2)

Ticket-lint: no errors. Only `sibling-overlap` warnings with later M7 tickets (ENG-279, 281, 283 to 307). They are shared doc, allow, and test files, each ticket edits different lines, and the later tickets are not in the dependency chain. Parallel runs are fine, but the rebase agent may meet textual conflicts in `commands/upgrade.md`.

## Checks
- Re-spec 2 fix is sound. At `origin/main`, `scripts/checks-evidence.sh` already holds the ci-wait `.py` edits: the call line, the `ci-wait.py` message, and the `ci-wait\.(sh|py)` parse. The pin is now a main merge-base, which `require_history` accepts.
- The old pin `196bb49f` is not in the main checkout's object store. That matches the ticket's account of a branch tip that left the fetched refs, so the re-pin is needed.
- Site lists match `origin/main`:
  - `commands/upgrade.md:56`.
  - `references/manage/drive.md:36`, `merge.md:47,50`, `prs.md:144,195`.
  - Docstrings in `babysit.py`, `gate.py`, `open-pr.py`, and `merge.py:17`.
  - No `checks-evidence.sh` hit in `docs/`, `README.md`, `templates/`, `agents/`, or `pipelines/`.
- Test sites match: `test_babysit.py` (106, 170), `test_gate.py` 243, `test_open_pr.py` 75, `test_automerge.py` (509, 538), `test_required_checks_end_to_end.py` line 1, and `test_plugin_callers.py` ROWS (279 to 288). The ticket gives a rule, not a list.
- The criteria are observable and avoid hard-coded counts. Criterion 2 is checked by git commands and a CI-mode test run. Risk `standard` fits: there is no `criticalPaths` symbol change and the line forms are unchanged. Unverified assumptions are listed. Open questions: none. On merge: `none`.

## Notes
- None blocking. The sibling-overlap items need no `Depends on` edit.

## Verdict
verdict: READY
