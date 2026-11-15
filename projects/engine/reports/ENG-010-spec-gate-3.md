# ENG-010 spec gate 3

Verdict: NEEDS_SPEC (one gap; both gaps from spec-gate 2 are closed).

Read at origin/main after `git fetch origin`. Ran shellcheck 0.9.0 (/usr/bin/shellcheck) over a `git archive` extract of `scripts` and `migrations` in /tmp/sc3.

## Gap-2 fixes confirmed

- Invariants now names "State upgrades are never skipped" with the no-migration note. Its Paths match `migrations/**` and `scripts/*state*.sh`.
- Unverified assumptions now records the one finding. Reproduced: `shellcheck -S warning scripts/*.sh migrations/*.sh` gives only `scripts/drive-loop.sh:59:8 SC2155`, exit 1. The line text matches the ticket. Scope lists the declare/assign split.

## Gaps

1. Context, Scope and Acceptance criterion 2 - the ticket says SC2086 (unquoted expansion) is "at warning severity or above" and that `-S warning` flags unquoted expansions. That is wrong. I ran `shellcheck -S warning` on a scratch script with `cd dir` and `ls $x`. Exit 1, but only SC2164 (warning) was reported. `shellcheck -f gcc` shows SC2086 is `note` severity, so `-S warning` filters it out. Criterion 2 says "an unguarded `cd dir` ... or an unquoted `$var` expansion makes that invocation exit non-zero". An implementer testing the `$var` case would see exit 0 and not know whether the gate or the ticket is wrong. Scope's "quote expansions ... where the shellcheck version in use reports them" will never trigger at `-S warning`. Fix:
   - Context: say the gate catches unguarded `cd` (SC2164, warning) and masked return values (SC2155, warning). Drop the claim that it catches unquoted expansions.
   - Criterion 2: use only the unguarded `cd dir` case. Optionally say an unquoted `$var` alone is not flagged at this severity.
   - Scope: drop or soften "quote expansions".
   - `owner` question only if the owner wants unquoted-expansion coverage. That needs `-S info` or `style`, which contradicts the decided `-S warning` and likely adds many findings. Otherwise the decision stands and this is a wording fix.

## Notes (non-blocking)

- Criterion 3 asks for a PATH with no `shellcheck`, but this sandbox has `/usr/bin/shellcheck`. The implementer must build a PATH that omits it while still finding `bash` and `python3`. Optionally say so.
- Checked and fine:
  - CI step name `Lint (bash -n, py_compile)` and the `commands.lint` string match the quotes.
  - REPO.md lines 115-116 (stale "No GitHub Actions workflows" text) are covered by On merge. "Tooling gaps" is at line 118.
  - CLAUDE.md line 8 is the only doc that mentions `bash -n`.
  - Risk high is consistent with `criticalPaths` (`lock.sh`, `migrate-state.sh`).
  - On merge is well formed (`; `-separated).
  - No test depends on lint.
  - Merging-stays-gated: no `gh` step is added.
  - Diagrams: none needed.
  - Open questions: none.
