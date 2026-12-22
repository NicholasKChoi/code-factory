# ENG-275 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-275-port-ci-wait.md`

Summary: "Port ci-wait.sh to ci-wait.py", Feature, M7, component scripts, about 130 LOC, risk standard.
`ci-wait` is in no `criticalPaths` entry and hits no strong-model trigger. Depends on ENG-264, ENG-266,
ENG-268, ENG-274. Scope follows the port recipe: a `loop`-kind model under the fake `gh` on the live `.sh`,
then `ci-wait.py` with every quirk kept (including a `gh` exit 124 counted as the bound), then callers, then
deleting the `.sh`.

Callers found on origin/main:
- `checks-evidence.sh` is the shell caller. Its call line, its printed `(ci-wait.sh exited N)` text, and its
  header change. Its `sed` over the bound line accepts both `ci-wait.sh:` and `ci-wait.py:` (Q1).
- `babysit.py` and `run-pass.py` go through the resolver. Only their text naming the script changes.
- The `merge.sh` header names the script and changes.
- No prompt, doc, README, or template names `ci-wait`.
- No parser of a `ci-wait` line other than the `sed` was found. The ticket tells the implementer to re-grep.

Diagram: a state diagram of the loop (usage, config, watch, poll, bound).

Open questions: none.

Overlap: none to merge or reorder. Lint is clean except one `review-only` warning. It is on the docstring-header
criterion, which is text no test can run. The earlier `sibling-overlap` warnings (ENG-267, ENG-282) came from
tokens I then removed from Scope. The earlier "ENG-268 has no graph row" error no longer printed on the final
run. Check that the graph row exists before launch.

Self-check (low-ticket checklist): not applicable, risk is standard.

Test-impact search: `test_ci_wait.py`, `test_required_checks_end_to_end.py`, `test_babysit.py`, and
`test_automerge.py` name the script. `test_run_pass.py`'s stub keeps working through the `.sh` fallback. The
ticket states these as a rule with examples.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-275-port-ci-wait.md
risk: standard
questions: 0
