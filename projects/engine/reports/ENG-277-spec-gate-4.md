# ENG-277 spec-gate 4

## Notes

- Checked at `origin/main`. ENG-270 (a Depends-on task) is `needs_spec` with no branch, so the "base after ENG-270" claims could not be read from code. I checked them against the ENG-270 ticket instead:
  - Scope item 3 and criterion 53 of ENG-270 rename `next.sh` to `next.py` in `merge-message.sh`'s counter call, header, and both failure texts.
  - ENG-270 item 3 names `test_merge_message.py`'s fake plugin dir stub.
  - Both agree with ENG-277's Context. ENG-277 depends on ENG-270, so it cannot start before that lands.
- Lint: no errors. The one `review-only` warning is criterion 8, which is about prompt text, so it may stay reviewer-confirmed. The `sibling-overlap` warnings name `commands/manage.md` (a `hubFile`), `commands/upgrade.md`, `README.md`, `CLAUDE.md`, and `test_allow_coverage.py`, and ENG-277 only searches the last three. The overlaps are mechanical, and the task graph already sequences the real dependencies (ENG-280 depends on ENG-277).
- Grounding at `origin/main` (spot-checked):
  - Every named site exists. `manage.md` mentions the script on lines 373 and 657 only. `upgrade.md` line 57 is the cost-list entry, and lines 40 and 49 are extensionless. `merge.sh` lines 39, 44, 187, 196, and 199 match the ticket.
  - The base `fail` steps are `PR read`, `title check`, `project profile read`, `task graph read`, `graph row lookup`, `ticket read`, `merge risk read`, `body build`, `counter call`, and `write`, plus `clean`'s removal failure. The Scope rule "every name the base passes" covers them, including `task graph read`, which the existing test lacks.
  - No `merge-message` mention exists in `README.md`, `CLAUDE.md`, `docs/`, `agents/`, `pipelines/`, `references/`, or `templates/`.
  - `test_merge.py`, `test_pr.py`, and `test_automerge.py` import `MergeMessageCase`, `GRAPH_HEADER`, and similar helpers from `test_merge_message.py`, but none names the script. Their assertions are untouched by the rename.
  - `plugin.script_cmd`, `allow.py --print`, and the `python3` rule form exist as the criteria assume.
- Minor: Scope does not spell out the shell call form in `merge.sh` (`python3 "$here/merge-message.py"` is the evident form, following ENG-270's `next.py` calls). It is unambiguous enough to leave.

## Verdict
verdict: READY
