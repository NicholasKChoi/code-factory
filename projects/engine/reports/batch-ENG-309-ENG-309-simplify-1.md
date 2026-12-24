# Simplify report: batch ENG-309-ENG-309

No members skipped. `/simplify` ran as a single inline pass (the Agent tool was unavailable, so no 4-agent fan-out).

Fixed: the usage-limit wait computation (reset + 120s, capped at CODE_FACTORY_DRIVE_LIMIT_WAIT, resume HH:MM) was duplicated in `usage_gate` and `one_pass`; it is now `Loop.reset_wait` in scripts/drive-loop.py.
Tests: `test_drive_loop*.py` (255 tests) pass; py_compile OK.
No rebase needed (single member). Nothing pushed.

simplify-proof: eng-309-port-drive-loop skill Launching skill: simplify
simplify-proof: eng-309-port-drive-loop commit b3c9e21ddc2cc6d1495711328ad4f59df9e8e3ea
