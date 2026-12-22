# ENG-279 spec gate 4

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-279-port-pr.md`, read at `origin/main` after `git fetch`. ticket-lint exited 0 with no errors. Its warnings are all `sibling-overlap`.

The two gaps from gate 2 are closed:
- The ticket now says "once ENG-270 lands" and adds ENG-270, ENG-273 and ENG-278 to Depends on.
- Acceptance criteria 3, 11 and 12 now test `origin.commit` as an ancestor of `HEAD` that holds `pr.sh` and no `next.sh`, and say the exact base tip is left to review.

## Notes

- **Graph out of sync (the manager must fix).** `TASK-GRAPH.md` row ENG-279 lists Depends on `ENG-264,ENG-266,ENG-268,ENG-270`. The ticket lists `ENG-264, ENG-266, ENG-268, ENG-270, ENG-273, ENG-278`. The ticket needs ENG-273 and ENG-278 first, because it edits the `rebases.py` docstring, the `stale-body.py` docstring and the `prs.md` stale-body paragraph. Sync the row before scheduling, or the ticket can start before they land.
- **Grounding.** The base `pr.sh` matches what the ticket quotes:
  - the header, the exit codes `0` to `4`, and the `unsaved (next.sh exit <c>)` line, which ENG-270 changes to `next.py` (ENG-270's Scope lists it);
  - the two embedded Python heredocs, `pr_title` and `stacked_standalone`;
  - `PrepareFailureTest.chmod_reports` with its `os.access` control check, at `test_merge_message.py:307`.
- `modelcheck.py` has `ModelCase`, `load_model`, `require_history` and `HISTORY_REPO`.
- `plugin.script_cmd` resolves a sibling `next.py` from its own directory and raises `FileNotFoundError` when neither `.py` nor `.sh` exists. A stub `next.py` in a copied scripts dir therefore works.
- **Edge the ticket does not state.** `pr.sh` ran `bash next.sh 2>/dev/null`, so a missing `next` script gave `unsaved (next exit 127)`. `pr.py` should catch `FileNotFoundError` from `script_cmd` and map it to the exit-4 path, and drop `next`'s stderr. Behavior-preserving, not main path.
- **Stale docs.** The base grep for `pr.sh` outside `migrations/` finds hits in these files. All are covered by Scope:
  - `agents/rebase.md` (111, 118, 139), `agents/tech-lead.md` (107, 109, 127, 131, 134, 138, 140, 145, 258, 265)
  - `commands/init.md` (183), `commands/manage.md` (66), `commands/upgrade.md` (65), `references/manage/prs.md` (48, 147)
  - `scripts/rebases.py` (31), `scripts/stale-body.sh` (3; ENG-278 moves it)
  - `test_allow.py` (116), `test_checkout.py` (2086), `test_pr.py` (13)
  - `test_python_allow_rules_migration.py` (168, 198, 282), which Scope leaves alone as frozen-migration input.
  - No hit in `templates/`, `docs/`, `README.md`, `bot/` or `hooks/`. The `next.sh` mentions at `tech-lead.md` 110 and 265 and `verdict.py` 61 belong to ENG-270.
- **Parsers of the `unsaved (next.* exit)` line.** None reads `pr.sh`'s stdout line. `gate.py` and `stale-body` use the `next.sh exit` text of their own `needs-you:` line, which is not this ticket's line.
- **Sibling overlaps** are hub files or one-line edits (`commands/*`, `test_allow.py`, `test_checkout.py`). The ENG-277 ordering is explained in Scope 4. Leave them parallel; the rebase agent resolves them.
- **Risk `standard` is right.** `scripts/pr.sh` is not a `criticalPaths` entry. The "Merging stays gated" invariant is covered by the `--draft` and gh-subcommand test in criterion 5.
- Criteria 8 and 9 are doc and docstring wording checks, which a reviewer may confirm.

## Verdict
verdict: READY
