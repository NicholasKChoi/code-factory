# ENG-010: Run shellcheck in lint and CI

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Merging stays gated (its `Paths:` include `scripts/**`; the ticket may touch those scripts but must not add a `gh pr create`, `ready`, or `merge` step); State upgrades are never skipped (its `Paths:` include `migrations/*.sh` and `scripts/migrate-state.sh`, which the ticket may touch; quote, guard, and directive changes alter no REPO.md field, state file format, or state dir layout, so no migration and no `stateVersion` bump is needed)
- **Unverified assumptions**: GitHub's `ubuntu-latest` runner image ships `shellcheck` on PATH (the CI step relies on it and fails loudly when it does not); `shellcheck -S warning` exits non-zero on any finding at warning or error severity and 0 when there is none; `pip install shellcheck-py` in a venv puts a working `shellcheck` binary in the venv's `bin/` on Linux; shellcheck 0.9.0 (at `/usr/bin/shellcheck` in the authoring sandbox) run at base as `shellcheck -S warning scripts/*.sh migrations/*.sh` gives exactly one finding, `scripts/drive-loop.sh` line 59 SC2155 (declare and assign separately, the `export CODE_FACTORY_LOCK_OWNER="drive-$(hostname)-..."` line), and none in `scripts/lock.sh` or `scripts/migrate-state.sh`; findings depend on the shellcheck version, so CI's or a venv's version may differ and report others
- **LOC estimate**: ~40 (`.github/workflows/ci.yml` Lint step, `commands.lint`, plus the declare/assign split in `scripts/drive-loop.sh` and any `cd`-guard or directive fix a different shellcheck version reports)
- **Depends on**: none
- **On merge**: REPO.md commands.lint: the new single-line command from the report that adds `shellcheck -S warning scripts/*.sh migrations/*.sh`, skipped with a note when shellcheck is absent; REPO.md Repo notes: replace the "No GitHub Actions workflows and no required checks" statement under CI behavior (it is stale, `.github/workflows/ci.yml` runs lint, unit, and acceptance) and the "`commands.lint` and `commands.unit` are the only automated gates" statement, and the "Tooling gaps" section gains shellcheck (installable locally with `pip install shellcheck-py` in a venv)
- **Source**: BACKLOG.md standalone chore "Add shellcheck to `commands.lint`"

## Context

`commands.lint` and the CI "Lint (bash -n, py_compile)" step only run `bash -n` and `py_compile`, which parse but do not catch a `cd` whose failure lets the next command run in the wrong directory. That class of defect has bitten the repo once: commit 0f9ec67 (message `x`, empty) came from a test whose `cd` failed and whose next `git commit` ran in this repo. At `-S warning`, shellcheck catches an unguarded `cd` (SC2164) and masked return values (SC2155, e.g. `export X="$(cmd)"`). It does not flag an unquoted expansion (SC2086 is note severity, filtered out at this level); unquoted-expansion coverage would need `-S info` or lower and is not part of the decision. The lint command is duplicated: REPO.md `commands.lint` (state dir) and the Lint step in `.github/workflows/ci.yml`.

Decided by the owner: the gate is `shellcheck -S warning scripts/*.sh migrations/*.sh`, the same in CI and `commands.lint`; CI fails when shellcheck is missing or reports a finding; local `commands.lint` skips shellcheck with a printed note when it is not on PATH. `tests/acceptance` is Python and is not shellcheck's concern; its `fixture.py` runs every subprocess with `cwd=self.code` (a scratch repo) by default, so the stray-commit cause is not recurring there and is out of scope.

## Scope

- Install route: use `shellcheck` from PATH when present; otherwise create a venv under the scratchpad, run `pip install shellcheck-py` in it, and use that venv's `bin/shellcheck`. If neither works, report `blocked` with the output rather than guessing at fixes. Record the version used; CI's version may differ from it.
- `.github/workflows/ci.yml`, Lint step: after the `bash -n` loop, run `shellcheck -S warning scripts/*.sh migrations/*.sh`. A missing `shellcheck` fails the step (no skip in CI), so the gate cannot silently pass. Rename the step so its name no longer says it runs only `bash -n` and `py_compile`.
- REPO.md `commands.lint` (state-dir file, applied through `On merge`): the current command plus the same shellcheck invocation, run when `shellcheck` is on PATH and otherwise skipped with a printed note that says shellcheck was not found and was skipped; the skip exits 0. The command stays a single line (REPO.md stores it as one quoted YAML scalar), and a `bash -n` or `py_compile` failure still exits non-zero. The implementer writes the exact string in the report for the manager to apply.
- `scripts/*.sh`, `migrations/*.sh`: make the tree pass the invocation. Fix real findings without changing behavior: split the SC2155 declare-and-assign in `scripts/drive-loop.sh` (same value, same export, same behavior), and guard `cd` or fix any other warning-level finding the shellcheck version in use reports. `scripts/lock.sh` and `scripts/migrate-state.sh` are REPO.md `criticalPaths` (hence Risk high): in them only `cd` guards, declare/assign splits, quoting needed by a finding, or a directive is allowed, no control-flow or logic change. Where a finding is a deliberate pattern (for example intentional word splitting), add a targeted `# shellcheck disable=SCxxxx` directive with a short reason on the line above, never a file-wide disable or a repo-wide config that turns codes off.
- `CHANGELOG.md`: a line under `## Unreleased`.
- Docs: `CLAUDE.md` says a changed script is checked with `bash -n`; that stays true but is incomplete once shellcheck gates, so it gains shellcheck. No doc under `docs/` or `README.md` states what lint runs (spec-gate search); the REPO.md Repo notes statements are handled under On merge.
- Tests: no existing test depends on the lint command (the search of `bot/tests` and `tests/acceptance` found none), so none change.

**Out of scope:** shellcheck over `hooks/`, `bot/`, or Python; a `.shellcheckrc` that disables codes globally; style-severity findings; rewriting scripts beyond findings; adding a test-harness guard against a failed `cwd`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `shellcheck -S warning scripts/*.sh migrations/*.sh` exits 0 on the branch; the implementer records the command, the shellcheck version, and the output in the report. (respec 1)
- [ ] The CI Lint step runs `shellcheck -S warning scripts/*.sh migrations/*.sh` and fails the job when shellcheck reports a finding or is not installed. A scratch script containing an unguarded `cd dir` followed by a command makes that invocation exit non-zero (an unquoted `$var` alone is not flagged at this severity); the implementer records the command and its output in the report. (respec 1) (respec 3)
- [ ] The new `commands.lint` is a single line. The implementer runs that exact string from a code checkout of the branch twice, once with the venv's shellcheck on PATH and once with a PATH that excludes shellcheck, and records both exit codes and outputs: with shellcheck present it runs shellcheck and exits 0; with it absent it prints the skip note and exits 0. `/usr/bin/shellcheck` exists in the sandbox, so "absent" means running with a PATH that omits it (for example `env PATH=<dir>` where `<dir>` holds only symlinks to bash and the tools lint needs), not merely not installing it. A `bash -n` failure in a scratch copy of a script still makes it exit non-zero. (respec 1) (respec 3)
- [ ] Every `# shellcheck disable=` directive added names a single code and carries a reason; no directive disables a whole file and no config file lowers the severity.
- [ ] Changes to `scripts/lock.sh` and `scripts/migrate-state.sh`, if any, are only `cd` guards, declare/assign splits, quoting needed by a finding, or directives; the report lists each such change. (respec 1) (respec 3)
- [ ] Pre-existing behavior of the changed scripts is unchanged: `python3 -m unittest discover -s tests/acceptance` and `commands.unit` pass with no assertion edited.
- [ ] No doc under `docs/`, `README.md`, or `CLAUDE.md` states that a changed script is checked only with `bash -n`, or that CI has no workflows.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: shellcheck severity and missing-tool behavior were open questions; Risk ignored the `criticalPaths` scripts; no install route or size bound; the `commands.lint` criterion could not be run before On merge.
- Changed: folded the owner's decision (`-S warning`, CI fails when missing, local skip), Risk high with a quote/guard-only rule for `lock.sh` and `migrate-state.sh`, venv `shellcheck-py` install route and ~400-line split rule, criterion 3 runs the exact single-line string with shellcheck present and hidden; dropped the script count.
- No branch work exists yet.

## Re-spec 2 - 2026-11-15

- Underspecified: Invariants omitted "State upgrades are never skipped" for `migrations/*.sh` and `scripts/migrate-state.sh`; the unverified assumption said findings were unknown, though shellcheck 0.9.0 reports one at base.
- Changed: added the invariant with the no-migration note; recorded the one known finding (drive-loop.sh SC2155) and added its declare/assign split to Scope; dropped the moot ~400-line split rule; install route prefers shellcheck on PATH, keeps the venv fallback, and notes version drift.
- No branch work exists yet.

## Re-spec 3 - 2026-11-15

- Underspecified: Context, Scope, and criterion 2 claimed `-S warning` flags unquoted expansions; SC2086 is note severity and is filtered out.
- Changed: Context names SC2164 and SC2155 as what the gate catches; criterion 2 uses only the unguarded `cd` case; quoting language dropped from Scope; criterion 3 says "absent" means a PATH excluding `/usr/bin/shellcheck`. The owner's `-S warning` decision is unchanged.
- No branch work exists yet.
