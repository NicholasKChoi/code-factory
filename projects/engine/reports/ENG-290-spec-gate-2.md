# ENG-290 spec-gate report 2

Read at `origin/main`. ENG-289 is not integrated (status draft, no branch), so the lock.py facts come from its ticket. A scratch checkout was not needed.

ticket-lint exited 0. It gave sibling-overlap warnings and two review-only warnings.
- The sibling-overlap warnings name `commands/upgrade.md`, `scripts/drive-loop.sh`, `plugin.py`, `test_allow_coverage.py`, and `test_drive_loop.py`. Every sibling is another M7 port that depends on ENG-264, ENG-266, and ENG-268. This ticket names those files only as places where nothing changes, or as places where each port edits its own lines. The overlap is not a conflict.
- The review-only warnings are criteria 7 and 8 (the module docstring and the wording at the named sites). Both are about prose, which a reviewer may confirm.

## Checks

1. **Grounded scope.** `agent-phase.sh`, its heredoc, `drive-loop.sh` lines 29, 35, 157, and 249, `test_agent_phase.py` (`SCRIPT`, the `bash` call, `LOCK`), and `test_drive_loop.py` (`session_hooks` at line 1053, `GUARDS`) all exist as described. A search for `agent-phase` outside `migrations/` finds only those sites and `modelcheck.py:25`. That line is a list of names with no extension, so it needs no edit. **One factual error**, listed in the gaps below.
2. **Testable criteria.** Each criterion names a test or a model. Nothing pins a stale count or a closed list.
   - Existing tests that depend on the change are `test_agent_phase.py` and `test_drive_loop.py` (`session_hooks` and `GUARDS`/`RESOLVED`). Both are named in Scope.
   - `plugin_copy` copies the whole `scripts/` directory, so the new `.py` reaches the copied plugin root and no other test needs an edit.
3. **Open questions.** None.
4. **Invariants.** Stated.
5. **Contracts.** `script_cmd(name, *args)` and `FileNotFoundError` match `plugin.py` at the base. The `modelcheck.py` `ModelCase`, `MODEL`, and `origin.commit` shape matches the base.
6. **Dependencies and size.** About 40 LOC, so the size is fine. The ticket uses `plugin.py` and `script_cmd` from ENG-265 but does not list it under Depends on. ENG-266 depends on ENG-265, so the link holds transitively. Adding it is optional.
7. **Diagrams.** Present.
8. **Decisions.** The body agrees with the M7 design: the model comes first, the `.sh` is archived through `old_scripts`, and the hook is non-blocking at the merge.
9. **On merge.** `none`.
10. **Risk.** `standard` is right. `agent-phase` is not in `criticalPaths`, and the lock behavior is unchanged.
11. **Docs.** No other file names `agent-phase`.
12. **Input validation.** The payload has two read fields and no nesting, so hand-parsing is fine.
13. **Correct as written.** The quoted heredoc behavior matches the `.sh`. `except (ValueError, KeyError, TypeError)` lets `RecursionError` escape, and the `.sh` then exits 0 through `|| exit 0`. The ticket's criterion 4 and Scope item 2 carry that over. The ENG-289 ticket edits the `agent-phase.sh` header to say `lock.py`, so "the header already says `lock.py`" holds once ENG-289 lands.
14. **No throwaway work.** ENG-309 ports `drive-loop.sh` later, but this ticket only touches comment text there. The comment edits are small, and the `agent-phase.sh` text they replace would be stale anyway.
15. **Unverified assumptions.** Listed.
16. **Untested hotspots.** The ticket is `standard`, so this item does not apply.
17. **Rule exceptions.** The ticket adds none.

## Notes
- Scope item 3 says "no literal-path check-list entry". Confirmed: `plugin_files` in `drive-loop.sh` does not list `agent-phase`, and `guards` resolves it.
- The Unverified assumptions field writes the hook command as `<python> <path>.py`, and Scope writes it as `<sys.executable> <root>/scripts/agent-phase.py`. Both mean the same thing.

## Spec gaps
- Scope intro - it says "`plugin.py` ... absent at the base", but `scripts/plugin.py` exists at `origin/main` (ENG-265 is integrated, and `script_cmd` is already there), so an implementer could try to add or overwrite it - fix: in the Scope intro, delete `plugin.py` from the list of added files absent at the base, and say that `plugin.py` exists (ENG-265) and is used unchanged [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
