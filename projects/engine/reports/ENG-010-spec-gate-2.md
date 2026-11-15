# ENG-010 spec gate 2

Verdict: NEEDS_SPEC (one small gap; everything else passes).

Read at origin/main after `git fetch origin`. Ran shellcheck 0.9.0 (present at /usr/bin/shellcheck here) over a `git archive` extract of `scripts` and `migrations` in /tmp/sc.

## Gaps

1. Invariants - the field names only "Merging stays gated". The ticket may edit `migrations/*.sh` and `scripts/migrate-state.sh` (the Scope names the latter). Both match the `Paths:` of "State upgrades are never skipped" (`migrations/**`, `scripts/*state*.sh`, `scripts/init-state.sh`), and `scripts/state-version.sh` would match too. An implementer could not tell whether the rule applies. Fix: add that entry, with the note that quoting, guard, or directive changes alter no REPO.md field, state file format, or state dir layout, so no migration or `stateVersion` bump is needed.

2. Unverified assumptions - the last item ("the number and kind of findings in today's scripts is not known, shellcheck could not run") is now stale. shellcheck 0.9.0 at base reports exactly one finding at `-S warning`: `scripts/drive-loop.sh:59:8 SC2155` (`export CODE_FACTORY_LOCK_OWNER="drive-$(hostname)-..."`, declare and assign separately). Neither `lock.sh` nor `migrate-state.sh` has a finding, and no `cd` or quoting finding exists. Fix: replace the item with this result and say that the findings depend on the shellcheck version. Add that the SC2155 fix is a declare/assign split with the same behavior, so Scope's fix list ("quote, guard `cd`") names it. The split rule (~400 lines) is then almost certainly moot.

## Notes (non-blocking)

- Risk high holds only as a ceiling. With one finding outside `criticalPaths`, `lock.sh` and `migrate-state.sh` may go untouched. High is the safe label; the ticket agent may lower it if no critical file changes.
- Version drift: the CI runner's shellcheck, the pip `shellcheck-py` and any local binary can differ, and a newer one can add findings later. Consider recording the version CI used in the report. Pinning is optional.
- Checked and fine:
  - The CI step name `Lint (bash -n, py_compile)` and the `commands.lint` string match the ticket's quotes.
  - The 0f9ec67 claim is correct (message `x`).
  - REPO.md lines 115-116 carry the stale "No GitHub Actions workflows" text. They are covered by On merge.
  - `CLAUDE.md` line 8 is the only doc that mentions `bash -n`.
  - No test depends on the lint command.
  - SC2164 and SC2086 are warning severity, so criterion 2 can fail.
  - On merge is well formed.
  - The Diagrams, Open questions and Docs fields are fine.
