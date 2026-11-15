# ENG-010 spec gate 1

Verdict: NEEDS_SPEC

Checked against origin/main. The 19 scripts exist (17 in `scripts/`, 2 in `migrations/`) and all carry a
shebang. `0f9ec67` exists with message `x`. The current `ci.yml` Lint step and `CLAUDE.md` line 8 match
the ticket's quotes. No doc under `docs/` or `README.md` states what lint runs, so the only doc edits are
`CLAUDE.md`, the REPO.md Repo notes, and the CHANGELOG. Diagrams, On merge format, Depends-on and input
validation are fine.

## Gaps

1. Open questions / Testable criteria - the shellcheck severity is undecided but criterion 1 is defined
   as "at the severity the owner chooses". Both open questions are labelled owner, and the severity
   decides the main acceptance check. The implementer would pick `-S warning` from the "assumes" note,
   but a reviewer cannot tell whether that was decided. (owner) Fix: the owner answers, or the ticket
   states "`-S warning`" outright as the decision, with CI and `commands.lint` both using
   `shellcheck -S warning scripts/*.sh migrations/*.sh`. Do the same for skip-locally and fail-in-CI:
   state it as decided and drop it from Open questions. The "existing 19 scripts" count in the question
   also goes stale; say "the scripts" instead.

2. Risk - `standard` is understated. REPO.md `criticalPaths` lists `scripts/lock.sh` and
   `scripts/migrate-state.sh` with no `symbols`, so any non-test change to either file means high. The
   shellcheck findings are unknown, so the ticket may touch them. Fix: set Risk `high`, or add a rule
   such as "a fix that edits `lock.sh` or `migrate-state.sh` makes this ticket high and is reported as
   such". The simpler fix is to state that those two files are fixed only with a quote or guard change
   that keeps behavior, and to set Risk `high`.

3. Grounded scope / size - the outcome is unbounded and the ticket's own path is "report `blocked`" if
   shellcheck cannot be installed in the implementer sandbox, which the author also could not do. The
   ticket depends on an unprovisioned tool. Fix: name the one install route the implementer uses
   (`pip install shellcheck-py` in a venv under the scratchpad), and add a fallback: if the findings
   exceed ~400 lines of change, split the fixes into a prior ticket and keep this one to the CI and
   `commands.lint` wiring. Without it the LOC estimate of ~40 is a guess.

4. Testable criteria - criterion 3 (the `commands.lint` skip-when-absent behavior) has no way to run
   it: `commands.lint` lives on the state branch and lands only through On merge. Fix: have the criterion
   state that the implementer runs the exact new string from a code checkout, once with shellcheck on
   PATH and once with it hidden (`PATH` without it), and records both exit codes in the report. Also say
   whether the string must be a single line (REPO.md stores it as one YAML scalar).

## Notes

- Criterion 2's "scratch script that fails" is a one-time demonstration; acceptable, but record it as a
  command and its output.
- shellcheck does not follow `source` without `-x`. No script sources another today, so this is moot.
- REPO.md `commands.lint` is a value change, not a format change, so no migration is needed.
- No other open ticket overlaps (ENG-011 and ENG-012 do not touch lint or the scripts' quoting).
