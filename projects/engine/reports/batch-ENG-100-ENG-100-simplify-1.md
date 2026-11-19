# Simplify ENG-100 (eng-100-control-py)

Loaded common.md, styleSources (CLAUDE.md, references/common.md, commands/upgrade.md), and LESSONS.md.
Invoked /simplify on the branch diff (scripts/control.py, bot/intake.py, scripts/allow.sh, CHANGELOG.md, tests).
Reviewed the four angles (reuse, simplification, efficiency, altitude) inline rather than through four spawned agents.

Findings: none worth changing. control.py reuses intake helpers and lock.sh; the shared duplicate check lives in
intake.add; no repeated I/O or dead code. One minor recompute of the bullet in the duplicate path of file_item was
left, since removing it would change intake.add's contract.

Checks: `python3 -m unittest discover -s bot/tests` OK (91 tests, 21 skipped); lint (bash -n, py_compile) ok.
No commit made; working tree clean.

simplify-proof: eng-100-control-py no-change /simplify reviewed the ENG-100 diff and changed nothing.
