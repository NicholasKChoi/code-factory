# ENG-109 review 3

Verdict: APPROVE. Branch eng-109-control-fit-exit4-cap, tip 5ed18166f38bbff3f787c840c6b8dc136b048984, base main.

## Blocking findings
None.

## Acceptance criteria
- Regression test fits cap, drive and file, with and without board: pass. LongPathTest covers all four rows; implementer record shows it failing at the base on the 1900 cap assertion (2347, 4551, 2338).
- Fallback still says the request waits and how to start the drive; request file written: pass. Test checks the request file, the BACKLOG bullet, "The drive request waits", "drive-loop.sh", and "question-bot.sh start" with a board. The fallback-empty mutation fails all rows.
- Boundary: pass. Binary search on the reply, with full commands whole at `low` and fallback at `high`. The drive rows catch `<=` -> `<` and `<= CAP+1`. File rows pad to exactly 1900, so `len(short)+growth > 1900` is vacuous there; the drive rows give the tight check on the same `waiting` code, so this is only a note.
- `fit` never adds `…` to an empty text: pass. Direct `fit` test plus the exit-4 rows. Checked the arithmetic of the second assertion by hand.
- Existing tests unchanged: pass. The test diff only adds. I ran test_control: 36 pass. py_compile ok.
- No INVARIANTS regressions: pass. No `gh` call added.

## Invariants touched
Merging stays gated: holds (no gh call).

## Checks
- Contract: the switch is decided once in `waiting`. `len("…" if text else "")` matches `fit`'s minimum cut. Head is bounded by the filesystem name limit (slug is the basename), so the fallback fits.
- Docs: the docstring and CHANGELOG sentences match `waiting`. grep of commands/ and docs/ finds no exit-4 wording.
- Lint: `commands.lint` portion that applies (py_compile on scripts and tests) passes. shellcheck is not relevant, no .sh changed.
- Bot: no `reviewBot` block in REPO.md; skipped.
- Repo checklist, Every diff: no REPO.md format change; CHANGELOG entry present.
- UI inspection: not applicable.

## Non-blocking notes
- tests/acceptance/test_control.py `long_project` uses `getattr(self, "made", 0)`; a setUp attribute would be cleaner.
- The "full commands would fit one char further" assertion is vacuous on file rows (see above).

## Coverage
Reviewed scripts/control.py, tests/acceptance/test_control.py, CHANGELOG.md in full. Ran test_control only (not the full acceptance suite).
