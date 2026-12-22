# ENG-314 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-314-stale-body-repo-no-slash.md

Summary: Bug, component scripts, Milestone none, Priority low, Risk low, about 10 LOC. Cause: `host, slug = repo.split("/", 1)` in the `check` branch of `stale-body.py` (and the `.sh` heredoc before it) raises `ValueError` on a repo argument with no `/`. The script exits 1 with a traceback, a code its header does not document (0, 2, 3). The argument-validation block never checks the repo, and the tests' `REPO` constant always has slashes. The fix rejects a slash-less repo through the existing `usage` helper (exit 2, no `gh` call, no change). It also adds a model input and transition, and a row in the `UsageTest` table. Depends on ENG-278 (`stale-body.py` is not on main yet) and ENG-279 (it edits the same script's docstring).

Diagrams: none (single-component change).

Docs: `references/manage/prs.md` Batch gate (Stale PR body). No doc states a repo-argument format, so none needs an edit.

Open questions: none.

Notes:
- I read `stale-body.py`, the model, and the tests at the ENG-278 branch tip `origin/eng-278-port-stale-body`, since main still has only the `.sh`. ENG-278 is in review (Rework 1). The ticket assumes the `UsageTest` table and the model's `from: *` usage rows keep their shape.
- The model's `sh` impl, run from `origin.commit`, would crash on the new input. Scope tells the implementer to use whatever the ENG-264 model format provides, or to raise a spec gap. I did not read the model format in `models/`.
- Lint: no errors. No `sibling-overlap` warnings remain. The only overlap that matters is ENG-279 on `stale-body.py`, which Depends on covers.
- This is a spec check only; I ran no mutation.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-314-stale-body-repo-no-slash.md
risk: low
questions: 0
