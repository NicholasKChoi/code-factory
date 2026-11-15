# ENG-010 implementer report 1

Status: needs_review
Branch: eng-010-shellcheck-in-lint, tip 92d56309c21423ff0fe2408bfc4c9127c2dd47cd
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-010-shellcheck-in-lint

## Files
- .github/workflows/ci.yml: step renamed "Lint (bash -n, shellcheck, py_compile)"; runs `shellcheck -S warning scripts/*.sh migrations/*.sh` after the bash -n loop (missing shellcheck fails the step).
- scripts/drive-loop.sh: `export X="$(...)"` split into assignment then `export CODE_FACTORY_LOCK_OWNER` (SC2155). Same value and export. Under `set -e`, a failing hostname/date now aborts the script where it was previously masked (negligible).
- CLAUDE.md: script check line now names `shellcheck -S warning`.
- CHANGELOG.md: Unreleased entry.
- No change to lock.sh or migrate-state.sh. No directives, no config.

## Install route
`/usr/bin/shellcheck` on PATH, version 0.9.0. The venv route could not be exercised: `python3 -m venv` fails (python3.12-venv/ensurepip missing; needs `sudo apt install python3.12-venv`). Not needed since shellcheck is on PATH. So "present" runs below used /usr/bin/shellcheck, not shellcheck-py (that unverified assumption stays unverified).

## Acceptance evidence
1. `shellcheck -S warning scripts/*.sh migrations/*.sh` at base: one finding, drive-loop.sh:59 SC2155. On branch: no output, exit 0.
2. Unguarded cd scratch script (`cd /nonexistent` then `rm -rf x`): `shellcheck -S warning` prints SC2164 (warning), rc=1. CI step runs the same invocation after the loop, so a finding or missing binary fails it.
3. Exact `commands.lint` string (single line), run in the checkout:
   - shellcheck on PATH: no output, rc=0.
   - PATH containing only symlinks to bash and python3: prints `shellcheck not found; skipped`, rc=0.
   - scratch `scripts/zz-bad.sh` containing `if then`: `syntax error near unexpected token 'then'`, rc=1 (file removed afterwards).
4. Tests: `python3 -m unittest discover -s bot/tests` 71 tests OK (18 skipped); `python3 -m unittest discover -s tests/acceptance` 234 tests OK (1 expected failure). No assertion edited. No new tests (ticket: none change; the lint-string cases are checked by hand above).

## commands.lint string for REPO.md (apply under On merge)
```
for f in scripts/*.sh migrations/*.sh; do bash -n \"$f\" || exit 1; done && python3 -m py_compile bot/*.py scripts/*.py tests/acceptance/*.py && if command -v shellcheck >/dev/null 2>&1; then shellcheck -S warning scripts/*.sh migrations/*.sh; else echo \"shellcheck not found; skipped\"; fi
```
(shown with the YAML double-quote escapes, as in REPO.md.)

## Doc claims
- CLAUDE.md: "Check a changed script with `bash -n` and `shellcheck -S warning` (CI runs both)": true per ci.yml Lint step.
- CHANGELOG.md entry: "CI fails when shellcheck is missing; the local command skips it with a note": ci.yml has no skip; the string above has the skip branch.

## Other
- Mutation checks / pinned outputs: none (no tests written, no bug ticket).
- Codegen/build: not set. Lint: the string above passes. Invariants: no gh pr create/ready/merge added; no migration or stateVersion change needed (no REPO.md field format change).
- Out-of-scope: CI's shellcheck version may differ from 0.9.0 and report other findings; first CI run is the check. REPO.md On-merge edits (lint string, stale CI notes, Tooling gaps) are for the manager.
