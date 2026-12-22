# ENG-298 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-298-port-test-parallel.md

Summary: "Port test-parallel.sh to test-parallel.py" (Feature, M7, scripts, standard risk, about 70 LOC, Depends on ENG-264, ENG-266, ENG-268). It follows the port recipe: model JSON and `test_test_parallel_model.py` on the live `.sh` first, then the `.py`, then the CLAUDE.md run line, then delete the `.sh`. The model runs a copy of the script in a fake plugin root with stub test modules, because the script finds the repo root from its own location. Criteria cover:
- the model passing on both impls;
- exit 2 for a bad `-j`, an unknown option, or an absent named module, with no module started;
- default module order (largest first, `test_*.py` only) and named order;
- the `-j` concurrency cap, tested both ways;
- cwd and `PYTHONPATH` for each module;
- failed logs printed in module-list order after the ok/FAIL lines, with the summary line and exit 1;
- the `cf-test-parallel.*` temp dir removed on every exit.

Risk: standard. No `criticalPaths` file is touched. Of the strongModelTriggers, only the concurrency one could apply, and it covers production concurrency. This is a local test runner, so it does not.

Callers: only `CLAUDE.md` names the script. Searches covered scripts, bot, hooks, commands, references, agents, pipelines, docs, templates, the README, tests, and the state-dir profile files. No other script prints or parses a line naming it, so Q1's both-forms rule needs no parser change. The ticket tells the implementer to re-run the search.

Diagrams: none (single component, no diagram required).

Open questions: none.

Overlaps and lint:
- `ticket-lint` reports no errors after the Invariants field was fixed. It leaves `sibling-overlap` warnings against many sibling port tickets. They name only hub files (`commands/upgrade.md`, `test_allow_coverage.py`, `REPO.md`, `ci.yml`) or `CLAUDE.md`. For `CLAUDE.md`, this ticket edits only the acceptance-suite run bullet, and siblings edit other lines (the shellcheck line, which belongs to a later ticket). The rebase agent resolves any conflict, so no `Depends on` is added.
- Two `path:` warnings are for `test-parallel.py`, a new file; the ticket says so.
- Two `review-only` warnings are for the CLAUDE.md and docstring text criteria, which no test can run.

Plan check: the plan's outline says "Caller: CLAUDE.md". That matches, and no REPO.md note names the script.

Not run: I ran no mutation check or scratch checkout. The ticket's criteria are new behavior tests for the `.py`, and none of them quotes a search count.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-298-port-test-parallel.md
risk: standard
questions: 0
