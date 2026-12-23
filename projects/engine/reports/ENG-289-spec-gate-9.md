# ENG-289 spec-gate report 9

Read at `origin/main` (fetched). No scratch checkout made. `ticket-lint.py`: 0 errors; warnings are all `sibling-overlap` (ENG-276, 279, 281, 283 to 286, and others) on shared prompts, `allow.py`, and hub tests. The edits are name changes in different regions, and the branch work already exists, so they can run in parallel.

Re-spec 2 closes the gap in implementer report 7. At the base, `scripts/allow.py` (lines 9-12, 111-112) emits the `.sh` rule only while `scripts/<name>.sh` is a file, and `test_allow.py:299` and `test_allow_coverage.py:239-242` use `lock.sh` samples that fail once it is deleted. Scope item 3 now has both switch to `lock.py`, and criterion 86 no longer lists them. The `collect_calls` text cases at `test_allow_coverage.py:205-206` only parse a string, and the implementer's run showed them passing.

Checked and fine:
- Grounded scope, testable criteria, open questions (none), invariants, contracts, dependencies and size, diagram, decisions, risk (`high`), input validation, and no throwaway work all match the previous READY (report 6). Nothing in re-spec 1 or 2 changes them.
- Criterion 86 now agrees with Scope item 3's left-alone list.
- The hotspots each have a failing test: the mutex primitive and file (77), the `--wait` attempt rule (76), the realpath hash (78), the unusable-mutex exit (79), and the deleted file (85).

Notes (non-blocking):
- `bot/run.py` `lock_sh` and `test_discord.py` `LOCK_SH` names may stay.
- Implementer report 7 found that `run-pass.py`'s `<name> exit N` text for a `lock` call is never printed. The `PORTED` addition has no observable effect. Harmless.

## Spec gaps

- Docs / On merge - `$FACTORY_DIR/CONTEXT.md` line 33 ("Manager lock files written by `scripts/lock.sh`") becomes untrue when `lock.sh` is deleted, and no field names it (On merge covers only the `REPO.md` `criticalPaths` swap). The implementer reported the same finding. Fix: add `CONTEXT.md Key surfaces: name scripts/lock.py as the writer of the manager lock files` to the On merge field, as a `; `-separated item. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
