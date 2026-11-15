# ENG-010 review 1

Verdict: **APPROVE**
Branch: eng-010-shellcheck-in-lint, tip 92d56309c21423ff0fe2408bfc4c9127c2dd47cd, base origin/main (one commit).
Type: Chore. Full review, not delta mode. No UI (commands.preview empty), so the inspection did not run.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. shellcheck exits 0 on the branch: **pass**. I ran `shellcheck -S warning scripts/*.sh migrations/*.sh` (0.9.0) in the review scratch: no output, rc=0. The implementer report records the command, version, and base finding (drive-loop.sh:59 SC2155).
2. CI Lint step runs the invocation and fails on a finding or a missing binary: **pass**. `.github/workflows/ci.yml:19` runs it as its own line in a `run: |` block. GitHub's default shell is `bash -e`, so exit 1 (a finding) or 127 (no binary) fails the step, and there is no skip. The report records the unguarded-`cd` scratch case: SC2164, rc=1. I reproduced it: a scratch `scripts/zz-mut.sh` with `cd /nonexistent` made the lint string exit 1 with SC2164. I removed the file afterwards.
3. Single-line `commands.lint`: **pass**. I ran the exact string from the report in the review scratch:
   - with shellcheck on PATH: rc=0, no output.
   - with `env PATH=<dir of bash and python3 symlinks only>`: printed `shellcheck not found; skipped`, rc=0.
   - A finding propagates, because the `if` returns shellcheck's status (the mutation above).
   - The report records the `bash -n` failure case (rc=1). The `for` loop's `|| exit 1` is unchanged from the current command.
4. Directives: **pass**. The diff adds none, and there is no `.shellcheckrc`.
5. lock.sh and migrate-state.sh: **pass**. The diff leaves both untouched.
6. Existing behavior unchanged, tests pass with no assertion edited: **pass**.
   - The diff touches no test file.
   - I ran `commands.unit`: 71 OK, 18 skipped.
   - The implementer records acceptance passing: 234 OK, 1 expected failure. I did not run acceptance (common.md, Processes).
7. Docs: **pass**.
   - CLAUDE.md now names shellcheck. No file in `docs/`, `README.md`, `agents/`, `commands/`, `pipelines/`, `references/`, or `templates/` mentions `bash -n` or "no workflows" (grep).
   - The stale REPO.md Repo notes are handled under On merge.
8. No INVARIANTS.md regressions: **pass** (see below).

## Chore check

- The owner sees no behavior change.
- `scripts/drive-loop.sh:59-60` sets the same value and exports it the same way. The only difference is on a failure path: under `set -euo pipefail` (line 21), a failing `hostname` or `date` now aborts the script instead of being masked. The implementer reported this.
- No test assertion changed.

## Invariants touched

- **Merging stays gated** (scripts/**): holds. The diff adds no `gh pr create`, `ready`, or `merge` call.
- **State upgrades are never skipped**: holds. The diff touches nothing under `migrations/`, `templates/`, or `scripts/*state*.sh`. The `commands.lint` value changes, but the field's format does not, so no migration is needed.
- **Rules agree across agents**: does not apply. The diff touches no file under `agents/`, `commands/`, `pipelines/`, or `references/`, and grep found no other statement of what lint runs.

## Doc claims

- CLAUDE.md:8: "Check a changed script with `bash -n` and `shellcheck -S warning` (CI runs both)". True: ci.yml:18-19.
- CHANGELOG.md: "CI fails when shellcheck is missing; the local command skips it with a note". True for ci.yml. True for `commands.lint` once the On merge string is applied.

## Linter

- `commands.lint` (current string and the proposed one): rc=0.
- shellcheck at warning severity: clean.

## Bot reconciliation

REPO.md has no `reviewBot` block, so there is nothing to reconcile.

## Review checklist (REPO.md)

- **Every diff**:
  - No REPO.md field or format change in the code repo. The `commands.lint` value goes through On merge.
  - No migration is needed.
  - No plugin paths changed.
  - CHANGELOG has an Unreleased entry.
- **Scripts**:
  - drive-loop.sh changes no git command, argument parsing, or exit code.
  - Under systemd, `hostname` and `date` come from the same PATH as before.
  - No staging changes.

## Non-blocking notes

- CLAUDE.md:8-9 and the new CHANGELOG.md:5 entry are not wrapped. CLAUDE.md lines are now 112 and 125 characters, and the CHANGELOG entry is one 249-character line. Nearby prose wraps at about 100 characters (CLAUDE.md:5-7, CHANGELOG.md:6-8). Rewrapping is cosmetic.
- The ticket's assumption that `ubuntu-latest` ships shellcheck is still unverified locally. The first CI run checks it, and it fails loudly if wrong. CI's shellcheck version may also differ from 0.9.0 and report other findings.
- The implementer could not exercise the venv `shellcheck-py` route because `python3-venv` is missing. It was not needed, since `/usr/bin/shellcheck` is present. Whoever applies the On merge Tooling-gaps note should know that this install route is unverified.

## Coverage

- **Reviewed:** `.github/workflows/ci.yml`, `CHANGELOG.md`, `CLAUDE.md`, `scripts/drive-loop.sh` (plus how lock.sh reads `CODE_FACTORY_LOCK_OWNER`), and the proposed `commands.lint` string.
- **Not run:** acceptance tests (by rule) and CI itself.
