# ENG-274 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-274-port-required-checks.md`

Summary: Port `required-checks.sh` to `required-checks.py` (Feature, M7, component scripts, standard risk, about 110 LOC, depends on ENG-264, ENG-266, ENG-268). Risk is standard: the script is not in REPO.md `criticalPaths`, and no strongModelTriggers item applies, because the port changes no behavior. The ticket covers:
- the model (`required-checks.json` and its test, kind `one-shot`, exits 0/2/5, passing on the live `.sh` first);
- the `.py`, whose module body is the heredoc and whose wrapper keeps the usage exit 2;
- the call lines in `ci-wait.sh` and `checks-evidence.sh`, switched to `python3 ...required-checks.py`;
- deleting the `.sh`;
- `test_required_checks.py` switched to the `.py`;
- the comment edits in `ci-wait.sh`, `checks-evidence.sh`, and the `run-pass.py` docstring.

Findings from exploring origin/main:
- No prompt, doc, template, bot, or hook names `required-checks.sh`, and the allow table does not list it, so no allow rule or prompt line changes.
- Migration `014-required-checks.sh` names only its own file, so it stays as is.
- Q1: no other script prints a line naming it and no parser reads one, so the owner's rule changes nothing here.
- The ENG-266 drive-loop check list does not include it.

Diagram: a Mermaid flowchart of the two shell callers, the script, and REPO.md.

Open questions: none.

Overlap and lint:
- Lint errors are fixed.
- The `sibling-overlap` warnings with ENG-267 and ENG-282 are from generic tokens (`origin/main`, `/REPO.md`, `README.md`) and one test file. ENG-267 edits only `allow.sh` mentions in `test_checks_evidence.py`, while K adds a test there. ENG-268 depends on ENG-267, so K runs after it.
- The `path:` warning names `required-checks.py` as a new file, which it is.
- `Depends on ENG-268` shows "no graph row" because ENG-268 is being written in parallel. The manager adds the row.
- The `review-only` warning stands for the comment-edit half of one criterion. That text is not runnable, and the model test covers the deletion half.
- ENG-274 depends on ENG-268, but the plan's L and M tickets (`ci-wait`, `checks-evidence`) must depend on ENG-274 because K edits their call lines.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-274-port-required-checks.md
risk: standard
questions: 0
