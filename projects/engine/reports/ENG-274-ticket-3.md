# ENG-274 ticket report 3 (re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-274-port-required-checks.md`

Both spec-gate gaps were `[mechanical]`, so I applied each stated fix and skipped re-exploration. I checked the base call sites in `ci-wait.sh` and `checks-evidence.sh` to confirm the exit-5 behavior.

- Scope test bullet: the new file is now named by path, `scripts/required-checks.py`, instead of the bare name.
- Criterion 4: the exit-5 stub case now states the behavior per script.
  - `ci-wait.sh` exits `5` and makes no `gh` call. It prints no message of its own on that branch.
  - `checks-evidence.sh` exits `5` with a stdout line that names `autoMerge.requiredChecks` and the unreadable REPO.md, and makes no `gh` call.
  - The tag is `(respec 1)`. I appended a `## Re-spec 1` section.
- Pattern search: the call lines I read in `ci-wait.sh` and `checks-evidence.sh` and the gate's grep for other mentions turned up no other bare uses of the new name.

Lint: no errors. Warnings:
- `sibling-overlap`: judged benign by spec-gate. The `run-pass.py` overlaps are a one-name docstring edit, and ENG-277 edits a different part of `checks-evidence.sh`. The `/REPO.md` and `origin/main` overlaps are text tokens, not shared files.
- `review-only` on criterion 6: its targets are comments and a docstring that no test can run.

Diagrams: the existing flowchart stays.
Open questions: none.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-274-port-required-checks.md
risk: standard
questions: 0
