# ENG-293 ticket report 7 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-293-port-discovery.md

## Summary

ENG-293, "Port discovery.sh to discovery.py" (component scripts, M7, Feature, standard risk, about 140 LOC, Depends on ENG-264, ENG-266, ENG-268, ENG-269). This re-spec folds in the one `[mechanical]` gap from review 6. I applied the stated fix: criterion 5 now says only the usage errors name `discovery.py`. An unknown command exits 1 with `unknown command: <cmd>` on stderr and names no script. Scope item 1 already pins that text and item 2 says the port fixes no `.sh` behavior, so the port stays behavior-preserving.

The base confirms the text: `scripts/discovery.sh` at origin/main does `sys.exit("unknown command: " + cmd)`, and every usage error names `discovery.sh`. The design does not call for the other choice. M7.md's "Script names in other scripts' output" covers only lines that name a ported callee, and says nothing about a script's own unknown-command error.

I ran the pattern search over the other message criteria. Criterion 4's `gh failed` line matches Scope's `{script} uncovered: gh failed...` form and stands. Criterion 3 asks only that the message name the argument. Scope is unchanged. The changed criterion is tagged `(respec 2)`, and `## Re-spec 2 - 2026-12-22` is appended. Branch work at `3ab5ce6` stands, because its port and model already print `unknown command: <cmd>`.

Diagrams: none. The ticket keeps its "no diagram required" line.

Open questions: none.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main` reports no errors. The `sibling-overlap` warnings stand. Each pairs ENG-293 with another M7 port ticket (ENG-276 to ENG-307) on a shared file: `commands/manage.md`, `commands/upgrade.md`, `README.md`, `scripts/drive-loop.sh`, `tests/acceptance/test_drive_loop.py`, `tests/acceptance/test_allow_coverage.py`, `plugin.py`, `code-repo.py`, `scripts/next.py`, `REPO.md`. These overlaps were there before this re-spec, which adds no new file. They come from the M7 plan running ports in parallel, with each port editing only its own script's call lines and mentions. A mechanical re-spec of one criterion is not the place to reorder the plan's graph.

Self-check of spec-gate items: n/a (standard risk; spec-gate runs it).

## Overlap

None new.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-293-port-discovery.md
risk: standard
questions: 0
