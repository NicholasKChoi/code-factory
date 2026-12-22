# ENG-271 spec-gate report 4

Base read: `origin/main`. Depends-on ENG-264, ENG-266 and ENG-268 are integrated in TASK-GRAPH. ticket-lint reported no errors. Its warnings were all `sibling-overlap`.

## Notes

- Sibling overlap (lint): ENG-269, 270, 289, 290, 291, 293 and 307 also touch `scripts/drive-loop.sh` or `test_drive_loop.py`, and many siblings touch `commands/upgrade.md`, `references/common.md` and `agents/*.md`. Each ticket edits different lines, so they can run in parallel. Whichever merges second needs a rebase. This does not block.
- The three gaps from report 2 are closed by re-spec 1.
  - The `drive-loop.sh` header edit is gone. Line 29 names the guard with no extension.
  - The `PluginUpdateTest` helper rule is stated: `script()` and the swap follow the form the copy holds, and the swap test uses a guard still in `.sh`.
  - `test_retro_gather.py` is handled: the copy loop and the `os.remove` of `pr-comments.sh` are both named.
- I re-searched the base for every name the three ports change. The only hits are the sites the ticket lists:
  - `agents/acceptance-test.md:109`
  - `agents/implementer.md:174`
  - `agents/retro.md:51`
  - `references/common.md:223` and `:246`
  - the `retro-gather.sh:42` header
  - `test_agent_foreground_guard.py`
  - `test_tree_record.py`
  - `test_retro_gather.py:112` and `:450`
  - `test_drive_loop.py` (`session_hooks`, `script`, `py_form`, and the per-session swap test)
  - `modelcheck.py` `BASE_NAMES` (source names only, no change needed)
  - `allow.py` (already emits both forms)
- The `.sh` bodies match what the ticket describes: the guard's deny text and exit 0, `tree-record`'s exits 0, 1 and 2 with no `hash` line on a git failure, and `pr-comments`' three `gh api` calls per PR in that order. `ENG-306` already assumes `pr-comments.py` exists after this ticket.
- Items 1 through 17 hold. Risk `standard` is right: none of the three scripts is a `criticalPaths` entry. No exception clause is added. Unverified assumptions are listed.

## Verdict
verdict: READY
