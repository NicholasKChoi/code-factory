# ENG-222 spec gate (report 4)

Checked at `origin/main`. `ticket-lint.py` exited 0 with one warning (sibling-overlap with ENG-223 on `templates/REPO.md`). I could not update the local `origin/code-factory-state` ref during fetch; that does not affect the base branch.

## Notes

- The sibling-overlap warning is spurious, as in report 2. ENG-222 only reads `REPO.md`, and ENG-223 bumps `stateVersion` there, so the two can run in parallel.
- Both gaps from report 2 are closed by re-spec 1.
  - Scope now states the line-count rule: the blob view's numbering, a final `\n` opens no line, and an empty file has no valid line. Criteria 3 and 6 name the boundary cases: last line, one past it, no final `\n`, and empty file.
  - The executable bit is a test on `os.access`.
- Grounding holds.
  - `templates/REPO.md` has `host`, `repo`, `baseBranch`, `stateBranch`, and `pushState` as top-level scalars.
  - `tests/acceptance/fixture.py` has `Scratch.stub_gh` and `ScratchCase`.
  - `tests/acceptance/test_lock.py` exists.
  - `scripts/allow.sh` has the `python3 $scripts/*.py *` rules, and `commands/upgrade.md` has the per-script "what a missing rule costs" list.
  - Design `M5.md` has the `scripts/link.py` section.
- Existing tests: `test_allow.py` and `test_allow_coverage.py` do not pin the whole rule set, so "no existing test changes" holds.
- Risk `standard` is right. The script only reads and adds no `criticalPaths` symbol or `strongModelTriggers` item.
- Unverified assumptions are listed, including the host's line numbering and the deployment and status fields.

## Verdict
verdict: READY
