# ENG-313: Reject a carriage return in merge.py's trailer and decline detail as a usage error

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated; Rules agree across agents; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 6 (two checks in scripts/merge.py `check_run` and `check_decline`, plus the docstring wording; tests are model rows)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md follow-up of ENG-280

## Context

`scripts/merge.py` `check_run` rejects only `\n` in the trailer, while `merge-message.py prepare` also rejects `\r`, so a trailer holding a carriage return passes the usage check, `prepare` fails with its usage text, and `Run.main` prints `declined #<pr> merge-failed: usage: ...` (exit 3) instead of failing with a usage error (exit 2) before any gh call. `check_decline` has the same one-sided test on `detail` (`check_qualify` already rejects both characters for `checks`), and the tests only pin the `\n` rows (`usage-trailer-newline`, `usage-detail-newline` in `tests/acceptance/models/merge.json`), which is why this was not caught.

Docs: `scripts/merge.py` module docstring (Exit 2 paragraph)

## Scope

- `scripts/merge.py`: `check_run` rejects a trailer holding `\r` as well as `\n`, and `check_decline` does the same for `detail`, each with the existing `<name> holds a line break` message and the usage exit 2. Any other check of a line break in these two values in this file gets the same treatment (search the file for `"\n" not in`).
- `tests/acceptance/models/merge.json` (and the module that drives it): add an input and a transition for a trailer holding a carriage return and one for a detail holding a carriage return, each from the same state and with the same exit and stderr as its `\n` sibling. The `\n` rows keep their assertions.
- The module docstring's usage-error paragraph already says "line break", which stays true; no doc text becomes untrue (the plugin's docs, commands, pipelines, and references were searched: the one mention of the trailer states no character rule).

**Out of scope:** `merge-message.py`, other scripts' validation, `qualify` and `refresh` checks.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `merge.py run` with a trailer holding a carriage return exits 2 with the trailer usage error and the usage text, makes no gh call, and prints no `declined` line; at the base it prints `declined ... merge-failed: usage: ...` and exits 3.
- [ ] `merge.py decline` with a detail holding a carriage return exits 2 with the detail usage error and writes no file; at the base it is accepted.
- [ ] The existing line-feed rows for trailer and detail keep their assertions and pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
