# ENG-161 spec-gate 4

Verdict: READY

ticket-lint printed no errors or warnings.

Both gaps from spec-gate 2 are closed by re-spec 1:
- Fallback is a counter suffix on the same second's name. Readers must accept it, and it must sort after the unsuffixed name and before later seconds (criterion 2).
- The same-name test fixes the clock with a `date` shim, and the fallback terminates under a frozen clock (criterion 1).

## Checked at origin/main
- `scripts/drive-loop.sh:141` builds `log=...%H%M.md`. The header write is at line 173, so the exclusive create fits at the assignment.
- `scripts/control.py:52` `DRIVE_LOG` and `last_drive_lines` (line 242) exist.
- `scripts/drive-cost.py:71` `LOG_NAME` exists, and its header line 6 states the minute format.
- `commands/manage.md:395` Run log states the minute format.
- A search of agents, commands, pipelines, docs, references, README and scripts found no other statement of the name format. `manage.md:1210`, `docs/guide.md:458` and `drive-loop.sh:17` say `drive-<time>`, which stays true.
- Tests that pin names are the ones Scope lists: `test_control.py:541`, `test_drive_cost.py:133`, `test_drive_loop.py`. The merge, stale_body, checks_evidence and next tests use names only as fixtures, so they are unaffected.
- No open questions, `On merge: none`, Risk standard is fine, and no exception clauses or external services are added.

## Notes (non-blocking)
- Sort rule: `-` (0x2d) sorts before `.`, so a `-N` suffix would sort before the unsuffixed name. `_` sorts after `.`. "Counter order" also needs a fixed-width counter, or `_10` sorts before `_2`. The ticket already requires both properties and a test, so the implementer will hit it.
- Locale: bash globs in a non-C locale can ignore punctuation when ordering. The readers of `run-*.md` rely on name order, so the suffix is safest when it also sorts right under `LC_ALL=C`.
