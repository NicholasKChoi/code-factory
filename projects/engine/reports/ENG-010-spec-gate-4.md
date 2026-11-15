# ENG-010 spec gate 4

**Verdict: READY**

## Verified
- Base `origin/main` scripts and migrations extracted to a scratch dir. `/usr/bin/shellcheck` is 0.9.0. `shellcheck -S warning scripts/*.sh migrations/*.sh` exits 1 with exactly one finding: `scripts/drive-loop.sh` line 59, SC2155. This matches the ticket's Unverified assumptions.
- A scratch script with an unguarded `cd dir` plus an unquoted `echo $x` exits 1 at `-S warning`, and the only finding is SC2164 on the `cd`. This confirms criterion 2 and the re-spec 3 claim that SC2086 is not flagged.
- `.github/workflows/ci.yml` at base has the Lint step "Lint (bash -n, py_compile)" with the `bash -n` loop and `py_compile`, as the ticket describes.
- `commands.lint` in REPO.md is a single-line `bash -n` and `py_compile` command, as described.
- REPO.md lines 115-116 contain the stale "No GitHub Actions workflows" and "only automated gates" statements. `On merge` covers them.
- `CLAUDE.md` line 8 says "Check a changed script with `bash -n`", and Scope covers it.
- No test under `tests/` or `bot/tests/` mentions shellcheck or depends on the lint command.
- The earlier gap (SC2086 severity) is fixed in Context, Scope, and criteria 2 and 3.
- Risk high is justified by the `criticalPaths` scripts. Invariants are named. Diagrams are not needed. Open questions: none. `On merge` is well-formed.

## Notes (non-blocking)
- Criterion 7 says no doc states "only with `bash -n`". `CLAUDE.md` does not say "only" today. The intended check is that it also mentions shellcheck.
- The venv's `shellcheck-py` version may report more findings than 0.9.0. Scope already says to fix or direct-disable those.
