# ENG-283 ticket report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-283-port-checkout.md`

## Summary

"Port checkout.sh to checkout.py" (Feature, M7, scripts, risk high, priority high). It follows the port recipe. The ticket resets `models/checkout.json` `origin.commit` to the PR base and adds `scripts/checkout.py`. Its docstring is the old header with `.sh` changed to `.py`, and the exit-5 and `convert` rerun text becomes `python3 '<self>' convert '<factory>'`. It switches the callers (prompts in `commands/`, `agents/`, `pipelines/`, `references/`, `rebase.sh`, the Python callers' message text, and the tests that run or name the script) and deletes the `.sh`. `code-repo` and `graph` are called through `script_cmd`.

Size: 800 LOC. It stays one ticket because it is one state machine over one on-disk contract. `clean` and `scratch` share `kind_of`, `read_rows`, and `remove_path`, so a split would tear them. Depends on ENG-264, 266, 268, 269, 273, 282.

Criteria cover each critical symbol with a named test case and the break it must catch:
- `read_rows`: an unreadable graph or archive of another project removes nothing; rows merge across projects with live winning.
- `judge_checkout`: the case table of kept and removed checkouts.
- `clear_scratch_path`: refusals leave the target intact; the own scratch is replaced.
- `remove_path`: a failed removal gives `kept (remove failed)` and exit 0.

Other criteria: both-impl model pass with the `.sh` gone, `task` work preservation (exit 4), the bounded fetch and HTTPS retry, per-call resolution of callees, `convert` judge order, no `gh` call, and message names (Q1) with parsers accepting both forms.

Diagrams: a flowchart of components and resources, and a state diagram of the `clean` path grouped read, act, record.

## Findings for the manager

- Q1 grep: no parser of a `checkout.sh ...` message line exists at origin/main 42dbe68. The ticket still makes the search the implementer's step 0 and records the result. Messages that name the script today are in `gate.py`, `rebases.py`, `run-pass.py` (text, `test_run_pass.py:1579-1580` expects them), and `rebase.sh` (the `scratch` stop reasons and the `cleanup:` line).
- Overlaps: `rebase.sh` call lines are edited by ENG-273 (graph port) and this ticket. ENG-273 is a dependency, so there is no conflict. ENG-284 (rebase port) must depend on this ticket, as the plan states.
- Hub files (`test_allow.py`, `commands/manage.md`, `docs/guide.md`) are rebase-resolved per the plan. The ticket tells the implementer to take the `python3` rule form for `checkout` in `test_allow.py` and `test_task_clones_migration.py`.
- No docs under `docs/`, `README.md`, or `templates/` name `checkout.sh` at the base. No bug-style `Docs:` line is needed (Feature).

## Lint

`ticket-lint.py --graph ... --spec` exits 0 with three warnings that stand:
- LOC 800 is above ~400. The estimate states why it is one unit.
- The `origin.commit` criterion is checked by review. The design assigns that check to the reviewer, because a test cannot know the PR base.
- A criterion names `checkout.sh` as the message the callers' tests must no longer see. It is proven by tests, and the warning is a false positive for a "code search".

The `ENG-273` "no graph row" warning from the first lint run is no longer printed; the final lint run showed none, and the row may exist now.

## Open questions

none

## Scratch checkouts

none made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-283-port-checkout.md
risk: high
questions: 0
