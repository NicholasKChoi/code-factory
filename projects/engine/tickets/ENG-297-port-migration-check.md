# ENG-297: Port migration-check.sh to migration-check.py and fail new `.sh` migrations

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: State upgrades are never skipped (the script enforces it: it checks the migration numbering against `templates/REPO.md` `stateVersion`; this ticket edits neither `migrations/` nor `templates/`, and its Paths do not match `migration-check`); Rules agree across agents (Paths include `commands/**`; `commands/upgrade.md` states the script's name and what it fails on); Plugin paths stay portable (Paths include `commands/**`; the prose names no absolute path); No owner answer is lost (Paths include `bot/**`; the search for callers found none there and nothing changes); Merging stays gated (Paths include `scripts/**`; the script calls no `gh`)
- **Unverified assumptions**: the archived tree the `sh` model impl runs (`git archive <commit> scripts`) holds only `scripts/`, so the old `migration-check.sh`, which reads `<its dir>/../migrations` and `<its dir>/../templates/REPO.md`, sees neither unless the model's builder places them beside the script (the model test must provide both for each impl); bash's glob order for `migrations/[0-9][0-9][0-9]-*` follows the locale's collation, and the tests use names whose order is the same under C and the common UTF-8 locales (distinct names differing in their first character after the number); the CI `check` job's `python3` is the 3.12 `actions/setup-python` interpreter, so `python3 scripts/migration-check.py` runs there
- **LOC estimate**: 60 (`scripts/migration-check.py` about 55: glob and number read, duplicate, gap, 000, and `stateVersion` rules, the new `.sh` rule, exit mapping; `commands/upgrade.md` prose about 5; `ci.yml` one line; tests, the model JSON, and docstring excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-272
- **On merge**: REPO.md commands.lint: replace `bash scripts/migration-check.sh` with `python3 scripts/migration-check.py`
- **Source**: M7.1, M7.2, M7.5, M7.6; `design/M7.md` Contracts "Ported script", "Migrations" (the `migration-check` bullet) and Behavior rules "port of `<name>`"; `plans/M7.md` row AG and the port recipe

## Context

`migration-check.sh` fails CI when migration numbers repeat, start at 000, skip a number, or when `templates/REPO.md` `stateVersion` is not the highest number. This ticket ports it to `migration-check.py` by the M7 port recipe (model first, then `.py`, then callers, then delete the `.sh`), keeping every output line and exit code, and adds the M7.5 rule: a `migrations/NNN-*.sh` with `NNN` above 019 fails, since new migrations are `.py` or `.md` after ENG-268 added the `.py` form. The new rule is the one behavior the port adds, so the model must not depend on it (it cannot hold on the old `.sh`).

## Scope

Pointers are to where to look; the milestone design owns the contract names, and ENG-264 (model checker) and ENG-268 (the `.py` migration form and its `upgrade.md` text) are used in their end state. The script calls no other script and no other script calls it, so it needs no `script_cmd` and no shell caller changes.

1. **Model, on the live `.sh` first.** New `tests/acceptance/models/migration-check.json` and `tests/acceptance/test_migration_check_model.py` (`from modelcheck import ModelCase`, class with `MODEL = "migration-check"`), written and passing on the live `scripts/migration-check.sh` before the `.py` exists. `script` is `migration-check`, `kind` is `one-shot`, `origin.path` is `scripts/migration-check.sh`, `origin.commit` is the PR's base tip (`origin/main` when the work starts, advanced when the branch is rebased; review checks it), and `exits` is `0`, `1`. States, inputs, and rows are the implementer's, within these rules:
   - The header's rules each have a state that fires only that rule: a consistent tree, a repeated number, a gap, numbering that does not start at 001 or is `000`, `stateVersion` off the highest in each direction, a missing `templates/REPO.md`, and `REPO.md` without a `stateVersion` line. The model is total over the states and inputs it declares; a world it does not declare is pinned by a plain test, not an `impossible` entry.
   - The script reads `../migrations` and `../templates/REPO.md` relative to its own file, and the archived tree for the `sh` impl holds only `scripts/` (Unverified assumptions). Every state is built so both impls read the same tree (for example through the checker's per-class path override, with a per-scratch copy of the script beside `migrations/` and `templates/` dirs the builder fills). A row that ran against the live repo's own migrations would change whenever a migration is added.
   - No state holds a `.sh` migration numbered above 019: the old `.sh` does not fail it, so such a row cannot pass on the `sh` impl. That rule is pinned by item 3's plain tests only.
   - Stdout patterns do not hard-code a root path.
2. **`scripts/migration-check.py`** (new, stdlib only, `#!/usr/bin/env python3`, run as `python3 <path>`). The docstring is the old header with every `migration-check.sh` changed to `migration-check.py` (including the name of the script that reads a migration's number), plus a line stating the new rule. Behavior is the base's, quirks kept (the design: a port never fixes behavior):
   - Reads the plugin tree the script lives in (the script's parent's parent, by its own location), takes no arguments, prints one line per violation to stdout, and exits `0` when none, `1` otherwise.
   - A migration is an entry of `migrations/` whose name starts with three digits and a `-`, whatever its extension; the number is those three digits read as base 10 (`008` and `009` are 8 and 9). A dangling symlink is skipped.
   - A number `000` is a violation naming the file. Two entries with one number are one violation naming the number and every file. A number missing between 1 and the highest is a violation naming it. With no migration the highest is 0.
   - `templates/REPO.md` missing, without a `stateVersion` line, or with a `stateVersion` (the first line of the form `stateVersion:` plus optional blanks plus digits, read as decimal) that differs from the highest number is a violation.
   - Each message line keeps the base's text (the existing tests pin it).
   - **New rule (M7.5).** An entry whose name ends in `.sh` and whose number is above 019 is a violation naming that file and saying new migrations are `.py` or `.md`. One line per such file. It is independent of the other rules: it is reported alongside them, never instead of one.
3. **Callers and docs**, per the port recipe:
   - Delete `scripts/migration-check.sh`.
   - `.github/workflows/ci.yml`, the "Migration numbers" step: runs `python3 scripts/migration-check.py`.
   - `commands/upgrade.md`: "Writing a migration" (as ENG-268 leaves it, listing the `.sh`, `.py`, and `.md` forms) states that a new migration is `.py` or `.md`, that existing `.sh` migrations stay as they are, and that CI fails a `.sh` numbered above 019; its sentence that CI runs `scripts/migration-check.sh` names the `.py` and lists the new failure with the old ones. Do not leave any statement there that offers `.sh` as a form for a new migration. The `.sh` branch of step 2 stays (it runs the existing migrations).
   - Searched for other sites, none to change: no `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `README.md`, `CLAUDE.md`, `templates/`, `bot/`, `hooks/` file names `migration-check` other than `upgrade.md`; no script or `migrations/*` file calls it (`migrations/*.sh` and `migrations/*.md` are frozen); the `allow` table has no entry for it (it is run by CI and `commands.lint`, not by a prompt), so `test_allow_coverage.py` needs none. The header comment of `migration-check.sh` that ENG-272 changes to name `state-version.py` is carried by the new docstring.
   - Tests that run the script switch to the new `.py` file (item 2), run under `sys.executable`, assertions kept. Every test that runs it, copies it, or names it in an expected string; example found: `test_migration_check.py` (the copy into the fake plugin dir, the `run_check` call, and `test_the_repos_own_tree_passes`). The implementer finds every other one by searching `tests/` and lists each edited test.
4. **Tests added** in `test_migration_check.py` (the criteria below) and `test_migration_check_model.py`.

**Out of scope:** `commands.lint` and the other lines of `ci.yml` (the CI ticket decides what lint covers once the ports land); the `REPO.md` edit itself (it is under On merge); migration 020 and the `.py` dispatch (ENG-268); any change to `migrations/*.sh`, `migrations/*.md`, `templates/REPO.md`, or migration numbering; porting any other script.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `models/migration-check.json` loads, every row passes on the `sh` impl (the live file until it is deleted, then the archive at `origin.commit`) and on the `py` impl, `exits` is `0` and `1` and each is used, every state is built so both impls read the same tree, and no row holds a `.sh` migration numbered above 019. `scripts/migration-check.sh` does not exist; a test fails if it does, since a live copy would be run in place of the archived one. (`test_migration_check_model.py`, `test_migration_check.py`)
- [ ] Behavior kept: a consistent tree mixing `.sh` and `.md` (numbers up to 019) passes with no output and exit 0; two files with one number fail with one line naming the number and both files, whatever their extensions; a gap and a tree not starting at 001 each fail naming the missing number; a `000` file fails naming it, alone or with others; `stateVersion` off the highest in either direction, a missing `templates/REPO.md`, and one with no `stateVersion` line each fail with one line; numbers `008` and `009` are read as base 10; the repo's own tree passes. (`test_migration_check.py`; each existing case keeps its assertion, now against the `.py`, which the base has no file for)
- [ ] New rule: on a tree numbered 001 to 019 plus `020-x.sh` with `stateVersion` 20, the script exits 1 with one line naming `020-x.sh`; the same tree with `020-x.py`, and with `020-x.md`, passes with no output; `019-x.sh` in a tree whose highest is 19 passes (the boundary, and `019` is not misread as octal); `021-x.sh` fails beside a passing `020-x.py`; and a number far above (`100-x.sh`) fails, so a test fails under a string compare, a `>=019` or `>020` threshold, or a check that reads only the highest number. At the base the `.sh` passes all of these. (`test_migration_check.py`)
- [ ] The new rule is reported with the others: a tree with a gap and a `.sh` numbered above 019 prints both lines, and a `.sh` numbered above 019 that is also a repeated number is named in both its duplicate line and its own line. A test fails if the new rule short-circuits the others or they short-circuit it. (`test_migration_check.py`)
- [ ] A test reads `.github/workflows/ci.yml` and asserts the "Migration numbers" step runs `python3 scripts/migration-check.py` and that the file exists; at the base the step names the `.sh`. (`test_migration_check.py`)
- [ ] `commands/upgrade.md` "Writing a migration" tells a maintainer that a new migration is `.py` or `.md`, that existing `.sh` migrations are unchanged, and that CI fails a `.sh` numbered above 019, and it names `scripts/migration-check.py` with all the failure causes it lists true of the script; no file under `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `.github/`, or `README.md` names `migration-check.sh`. `test_load_budget.py` and `test_allow_coverage.py` pass. (review reads this)
- [ ] Every test that ran `scripts/migration-check.sh` runs `scripts/migration-check.py` and keeps its assertions. The implementer lists every test it edits. (suite)
- [ ] `commands.lint` and the full acceptance suite pass (lint runs `bash scripts/migration-check.sh` until the `On merge` edit lands, so the implementer runs the `.py` form by hand and records it).
- [ ] No INVARIANTS.md regressions

## Open questions

none
