# ENG-301 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-301-port-decided.md

Summary: "Port decided.sh to decided.py with a state-machine model". Component scripts, Type Feature, Milestone M7, Risk standard. No `criticalPaths` entry or `strongModelTriggers` item applies: about 120 lines of logic, a one-shot script, no loop or concurrency. Depends on ENG-264, ENG-266, ENG-268. It follows the port recipe: model and model test on the live `.sh`, then the `.py` (heredoc becomes the module body, shell checks become Python with exits 2, 2, 1), then callers, then delete the `.sh` and set `origin.commit`. Criteria cover:
- the model's totality and its pass on both impls
- the exit codes and the `decided.py` name in messages
- identical stdout against the base script
- imports working from any working directory
- existing tests keeping their assertions
- no prompt, template comment, or doc naming `decided.sh`
- lint, load-budget, and allow-coverage

Callers found at origin/main (the rule is every site):
- `agents/research.md` (call line)
- `commands/upgrade.md` (allow-check list entry)
- `templates/QUESTIONS.md` (comment)
- `tests/acceptance/test_decided.py`

No shell or Python caller exists. No other script prints or parses `decided.sh`, so the Q1 rule has nothing to change. Scope item 6 has the implementer record that search.

Diagrams: none (single-component, no core loop).

Open questions: none.

Overlap: none of ENG-264..289 or ENG-307 edits `agents/research.md`, `templates/QUESTIONS.md`, or `test_decided.py`. The lint's `sibling-overlap` warnings stand for two reasons:
- `commands/upgrade.md` is a hub file (the allow-check list), and the plan says the rebase agent resolves it.
- `allow.py`, `allow.sh`, `test_modelcheck.py`, and `ARCHIVE.md` appear only as out-of-scope mentions or as the test's world data.

The lint's "path does not exist" warnings are for new files (`decided.py`) and the state file `ARCHIVE.md`.

Lint: the only errors were two Invariants entries, "Merging stays gated" and "No owner answer is lost". Both are now named, and the lint is clean apart from the warnings above.

Checkout: no scratch checkout was made; I read origin/main by `git show` and `git grep`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-301-port-decided.md
risk: standard
questions: 0
