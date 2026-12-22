# ENG-308 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-308-ci-lint-python.md

Summary: "CI lint covers ported Python scripts and only the frozen shell migrations". Type Feature, M7, component scripts, about 20 business-logic lines (ci.yml lint step, CLAUDE.md bullet), risk standard. REPO.md has no criticalPaths entry for ci.yml or CLAUDE.md. Depends on ENG-264, ENG-266, ENG-268, and ENG-269 through ENG-306 except ENG-282.

Scope:
- `ci.yml` job `check`: `bash -n` and `shellcheck -S warning` over `migrations/*.sh` only. `py_compile` over `bot/`, `scripts/`, `tests/acceptance/`, and `migrations/*.py`. The two prompt tests. `migration-check.py` runs exactly once, whether it stays in ENG-297's step or is folded into lint.
- The CLAUDE.md "check a changed script" bullet moves to match.
- New `tests/acceptance/test_ci_lint.py` reads `ci.yml`.

Criteria:
- No `scripts/*.sh` glob in the job.
- One case per lint command, each failing when only that command is removed.
- Every glob in the lint commands matches a file, so `migrations/*.py` is never empty. ENG-268 supplies it, which is why the dependency matters.
- CLAUDE.md prose, checked by review.
- `commands.lint`, `test_ci_shard.py`, the load-budget test, and the allow-coverage test pass.

On merge is the full final `commands.lint`: ENG-297's `python3 scripts/migration-check.py`, `scripts/*.sh` removed from the `bash -n` loop and from shellcheck, and `migrations/*.py` added to `py_compile`.

Diagrams: none (single-component, no core loop).

Open questions: none.

Overlap and warnings:
- ENG-307 (drive-loop model) names CLAUDE.md only in a search sentence and edits nothing there, so I set no dependency. `ticket-lint` warns `sibling-overlap` for that reason, and the warning stands.
- ENG-264, ENG-297, and ENG-298 do edit `ci.yml` or CLAUDE.md. All three are in Depends on.
- The `review-only` lint warning stands. The CLAUDE.md prose criterion is text no test can run.
- Accepted trade-off, written into Out of scope: while `drive-loop.sh` is the only `.sh` left in `scripts/`, CI does not `bash -n` or `shellcheck` it. The design chose this glob guard.
- `ci.yml` currently runs the two prompt tests only in the acceptance shards. Adding them to `check` is a duplicate run, which the plan intends.

Lint: `ticket-lint.py --graph --spec` reports no errors. The invariants errors from the first run are fixed.

No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-308-ci-lint-python.md
risk: standard
questions: 0
