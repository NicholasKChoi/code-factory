# ENG-278 spec gate (round 2)

I read the base at `origin/main` and ran both lint scripts. I made no scratch checkout. The ticket-lint run exited 1: five `path:` warnings and many `sibling-overlap` warnings.

## Checks that pass

- **Grounded scope.** The existing files and sites the ticket names are real.
  - `stale-body.sh` has the heredoc and the shell argument checks the ticket describes. The `next.sh exit` text is in the header and in the `unsaved` line.
  - `automerge.py` has the `stale-body.sh check exited <code>` and `could not start` messages.
  - `test_automerge.py` has `STALE_STUB` and the `stale-body.sh check exited 7` row.
  - `test_stale_body.py:52` runs the `.sh`.
  - `plugin.script_cmd` already prefers `.py` and falls back to `.sh`, so the callers need no change.
- **Test dependents.** Besides `test_automerge.py` and `test_stale_body.py`, the other tests that mention `stale-body` go through `script_cmd` by bare name. These are `test_plugin_callers.py`, `test_run_pass.py` and `test_drive_loop.py`, and none names the `.sh`.
- **Stale docs.** The sites the ticket lists match my search. They are `manage.md` 328 and 350, `upgrade.md` 67, `drive.md` 188-189, `merge.md` 16, `prs.md` 49-85, `automerge.py`, `gate.py`, `run-pass.py` 46 and the `merge.sh` header.
  - `docs/`, `README.md`, `.github`, `hooks`, `bot` and `templates` hold no mention of the script.
  - `scripts/allow.py` names it only by bare name, so it is not affected.
- **Risk, invariants, validation, diagrams, assumptions and rule exceptions.**
  - Risk `standard` fits. No `criticalPaths` symbol is touched, and the heredoc logic moves unchanged.
  - Invariants are named.
  - No schema-library trigger applies.
  - `Unverified assumptions` covers the fake `gh` lookup and the pinned old script.
  - The ticket adds no rule exception.

## Notes

- The shell `case` accepts `check` only with 4 to 99 arguments. `check:[4-9]` and `check:[1-9][0-9]` leave 100 or more arguments to fall through to the usage error. The model should record that as base behavior, or the ticket should say whether the `.py` keeps the cap. It is an edge case, so it does not block.
- ENG-269, ENG-272, ENG-273, ENG-299 and the other siblings in the overlap warnings only touch the same prompt files (`manage.md`, `upgrade.md`, `drive.md`) at different lines. That is a merge-order matter, not throwaway work.

## Spec gaps

- Scope items 2, 3, 4 and 5 (lint `path:` errors, lines 30, 35, 36 and 37) - these bare mentions of `stale-body.py` and `scripts/stale-body.py` do not exist at the base, and the ticket marks the file as new only in item 2's heading. The lint fails on them. An implementer would not guess wrongly, but the gate fails. Fix: in item 2's heading, say the new file is `scripts/stale-body.py`. Then mark the later bare mentions as that new file, or write them as "the new `scripts/stale-body.py`". No behavior changes. [mechanical]
- Depends on / No throwaway work (items 6 and 14), overlap with ENG-270, which has no ordering against this ticket. ENG-270's Scope edits `scripts/stale-body.sh`: its header text, and the `needs-you: ... body rewrite unsaved (next.sh exit <code>)` line that `unsaved` logs. It also edits `automerge.py`, `run-pass.py`, `test_automerge.py` (`next.sh exit 1` fixtures) and the `unsaved` line this ticket's model pins. This ticket deletes `stale-body.sh` and moves that text into `stale-body.py`. Whichever lands second edits a file or line the other removed or renamed. If ENG-270 goes second, it names a file that no longer exists. If ENG-270 goes first, this ticket's "each `next.sh` left as the base has it" and "the `unsaved` pattern accepts both names" instructions refer to a base that has already changed. ENG-277 and ENG-279 already depend on ENG-270 for the same reason. Proposed fix: add ENG-270 to `Depends on` (also in the TASK-GRAPH row). Then rewrite the ticket's `next.sh` handling for the post-270 base: the docstring and `unsaved` line say `next.py`, and the model pattern stops accepting both names. Alternatively, state the reverse order (ENG-270 depends on ENG-278) and have ENG-270 edit `stale-body.py`. The ticket author or owner picks the order.

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=1
