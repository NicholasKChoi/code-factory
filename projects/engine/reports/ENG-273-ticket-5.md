# ENG-273 ticket 5 (re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-273-port-graph.md`

## Summary

ENG-273, "Port graph.sh to graph.py with a state machine model". Component `scripts`, Milestone M7, Risk high. LOC estimate is now 175, up 5. Depends on ENG-264, ENG-266, and ENG-268, all integrated.

This re-spec folds in the one finding from review 4. That finding is a spec gap tagged `[mechanical]`, so I applied its stated fix and searched for the pattern; I did not re-explore the code. I took option (a): this port PR changes run-pass's callee text. The design's owner decision "Script names in other scripts' output" (design/M7.md) says it lands in the callee's port PR.

**Scope item 3, new bullet:** `Driver.script` in `scripts/run-pass.py` names a failed `graph` call `graph.py exit <N>`. This covers both the `sh(..., what=...)` failure and the `FileNotFoundError` `exit 127` text. Every callee not yet ported keeps `<name>.sh`. On how the text is built:
- It is explicit per callee and never comes from the file `script_cmd` resolved. That keeps ENG-265's rule, which pins an unported callee's `.sh` name even while a stub `.py` runs.
- run-pass holds the set of base names whose text names the `.py`. This ticket adds `graph`, and each later port adds its own name.

**Test rule:** in `test_run_pass.py` `test_a_failed_py_callee_is_named_by_its_sh_name`:
- the `graph` row now expects `graph.py exit 3`;
- the `code-repo` row keeps `code-repo.sh exit 4`;
- the implementer may rename the test.

**New `(respec 1)` criterion:** both rows hold. A test fails if the graph text keeps `graph.sh`, or if the text is built from the resolved file (the `code-repo` stub would then read `.py`).

**Pattern search:**
- In `scripts/`, `bot/`, and `hooks/`, run-pass is the only code that builds a `<name>.sh` callee text from a base name. `allow.py`, `plugin.py`, and `bot/run.py` build file paths, not messages.
- No test or parser reads `graph.sh exit`. The other `.sh exit` texts name other callees (`checkout.sh`, `batch-risk.sh`, `next.sh`, `babysit-start.sh`).

**Lint fixes:** ticket-lint `--spec` printed `path` errors on lines from before this re-spec, which I fixed:
- New files are now marked as new.
- The stale `scripts/allow.sh` reference now reads `scripts/allow.py`, ported by ENG-267.

**What still stands:** everything on the branch through `d1fdd6a`. Only `Driver.script`'s callee text and that one test row change.

## Diagrams

None. The ticket's sentence stands: this is a single-component change outside the core control loop.

## Self-check (spec-gate items)

Skipped: the ticket is `high` risk, so spec-gate runs the checklist. I ran the searches behind items 2, 11, and 17 for the changed text (`.sh exit` and `{name}.sh` in `scripts/`, `bot/`, `hooks/`, `tests/`, `commands/`, `agents/`, `references/`, `pipelines/`, and `docs/`). The results are folded into Scope item 3.

## Lint

`ticket-lint.py --graph … --spec /home/choin/git/code-factory origin/main <ticket>` exits 0 with no errors. Only `sibling-overlap` warnings remain. They pair ENG-273 with other M7 port tickets on shared prompt files and shared caller files, such as:
- `commands/manage.md`, `commands/upgrade.md`, `agents/tech-lead.md`;
- `scripts/gate.py`, `scripts/run-pass.py`, `scripts/reconcile.py`;
- `tests/acceptance/fixture.py`, `test_allow_coverage.py`.

Each port edits only the lines that name its own script, and those tickets have no branch yet, so they can run in parallel. This ticket is far along: it has a branch, and it was reviewed except for this gap. It would be wrong to make it wait on those tickets.

## Overlap with other tickets (manager action)

The new run-pass set of ported callee names is a section that later ports append to. run-pass calls these callees through `Driver.script`; for each, the ticket that ports it should take ENG-273's end state (add its name to the set and flip its row of the run-pass callee-name test) and set `Depends on: ENG-273` at its next spec or re-spec:
- `code-repo`: ENG-269
- `lock`: ENG-289
- `next`: ENG-270
- `push`: ENG-281
- `stale-body`: ENG-278
- `batch-risk`: ENG-299
- `checkout`: ENG-283, which already depends on ENG-273

As things stand, ENG-269 changes `run-pass.py` with no dependency on ENG-273, and its criterion behind the `code-repo` row of the same test would collide with this ticket. I did not edit those tickets.

## Open questions

none

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-273-port-graph.md
risk: high
questions: 0
