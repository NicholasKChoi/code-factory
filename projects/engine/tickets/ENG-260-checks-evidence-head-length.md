# ENG-260: Make checks-evidence.sh accept the same head length as merge.sh

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated (`scripts/checks-evidence.sh` feeds the Auto-merge checks condition); Rules agree across agents (`commands/manage.md` Auto-merge cites the `no-head` exit)
- **Unverified assumptions**: none (the stub `gh` in `tests/acceptance/test_checks_evidence.py` returns the head string the test sets, and the script's own regex is the behavior under test)
- **LOC estimate**: 5 (one regex and its header line in `scripts/checks-evidence.sh`)
- **Depends on**: ENG-252
- **On merge**: none
- **Source**: BACKLOG.md item "scripts/checks-evidence.sh:47 accepts a head of 7-64 hex digits but scripts/merge.sh run accepts a pin of 7-40" (follow-up of ENG-252)

## Context

`scripts/checks-evidence.sh` accepts a current head of 7 to 64 hex digits, while every other head, pin, and tip check in the Auto-merge path (`scripts/merge.sh` `run` pin, head, and base tip; `scripts/declines.py` `_HEX`; `scripts/rebase.sh`; `scripts/babysit-start.sh`) accepts 7 to 40. A 64-digit head therefore passes `checks-evidence.sh`, which prints `qualified at <64 digits>`, and the pin it yields is then rejected as a usage error by `merge.sh run` (and cannot be carried on a `no-head` decline line), so the PR is neither qualified nor cleanly declined.

### Cause

`scripts/checks-evidence.sh`, the `head` check after `gh pr view`: the pattern `^[0-9a-f]{7,64}$` is wider than the 7-40 pattern every consumer of the printed head uses. GitHub's `headRefOid` is a 40-digit SHA-1, so the extra width serves no real input. The existing tests use 40-digit heads only, so none covers a longer one.

Docs: `commands/manage.md` Auto-merge (the checks-evidence exit 1 "no current head" line)

## Scope

- `scripts/checks-evidence.sh`: narrow the accepted head to 7 to 40 hex digits so a longer head takes the existing "no current head" exit 1 path, the same as an empty or malformed head. Update the header comment only if it states the length (it does not today).
- Search found no other site in scripts, tests, docs, or prompt files that states the 64 limit; no doc becomes untrue. `tests/acceptance/test_checks_evidence.py` pins 40-digit heads only and is unaffected; add the new case there.

**Out of scope:** widening the other scripts to 64; any change to `merge.sh`, `declines.py`, or `ci-wait.sh`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A regression test in `tests/acceptance/test_checks_evidence.py` sets the current head to a 64-digit hex string and asserts exit 1, a "no current head" line, and that no `ci-wait.sh` or `pr checks` call is made and no `qualified at` line is printed; it fails at the base, where that head proceeds to the CI check.
- [ ] A head just over the limit (41 digits) is declined the same way, and heads of 7 and 40 digits still qualify as before (the boundary rows of the same table).
- [ ] Pre-existing tests in the file keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
