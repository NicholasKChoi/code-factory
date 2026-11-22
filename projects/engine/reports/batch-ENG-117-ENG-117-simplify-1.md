# Simplify pass, batch ENG-117 (eng-117-lock-sh-wait)

Ran /simplify (4 parallel agents: reuse, simplification, efficiency, altitude) on `origin/main...9ab65e1`.
Unit tests only: test_lock.py (36 OK) and test_drive_loop.py (10 OK); bash -n and shellcheck -S warning clean.

simplify-proof: eng-117-lock-sh-wait commit dd13315c556e5be18d391ac19f402e45f1858752

## Applied (scripts/lock.sh)
- `yield_file` computes the key in shell (`realpath | sha1sum | cut -c1-16`, same recipe as drive-loop.sh) instead of spawning python3 on every `yield-requested`.
- `positive_int` expands `${!1:-$2}` once into a local.

## Skipped
- Test table-collapsing (simplification 7), shared test helpers (reuse 2, 3): large test rewrite, risk high, outside a trim.
- Poll-interval/test-speed changes (decimal CODE_FACTORY_LOCK_POLL, cheaper pre-check, touch/date spawns): change contract or behavior.
- Altitude findings (wait as `acquire` result code, yield state in the lock record, yield as a loop stop reason, default-wait with `--no-wait`): redesigns of the reviewed contract.
- Header/doc comment trimming (simplification 4-6): the header states the script contract the LESSONS script-contract rule requires; not trimmed.
- Trap/argument-parsing restructuring in the wait block: exit codes 129/130/143 are tested; left as is.
