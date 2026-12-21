# ENG-262 implementer report 4

- Ticket ENG-262, branch eng-262-verdict-agent-list-stale, tip 2b40941318609cc169bd9d58806871f5eb0ca688
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-262-verdict-agent-list-stale

## Files touched
- `references/common.md`: Verdict block opening names babysitter and rebase; "eight" bullet reworded; closing sentence kept and consistent.
- `commands/manage.md`: routing sentence and missing-output bullet point at `scripts/verdict.py` WORDS (51522 -> 51456 bytes).
- `scripts/verdict.py`: docstring "a gate agent's report" -> "an agent's report".

## Search record
grep -iE "eight|no other agent|gate agent" over agents, commands, pipelines, references, docs, README.md, scripts/verdict.py. Hits: manage.md 202 and 743, common.md 288 and 296 (all fixed), verdict.py header (fixed), and `commands/upgrade.md:70` "every gate agent's verdict check is denied". I left upgrade.md alone: it describes the manager's own verdict.py calls, which cover only the eight non-script agents, so it states no list and is still true.

## Tests
- test_load_budget.py: 8 tests OK. test_allow_coverage.py: 19 tests OK. No assertion edited. Lint pieces (py_compile of verdict.py) fine. Prompt-only change: no unit tests added, no mutation items (`mutation-items.sh` would list none; no test files changed). No codegen/build configured.

## Doc claims
- common.md: "Babysitter and rebase reports are read by `scripts/babysit.py` and `scripts/rebases.py`, which apply no such condition: on any unparsed report the babysitter is launched once more, and the rebase agent is continued once; a second failure goes under Needs you." True per babysit.py `cmd_verdict` (launch(retry=True), then needs_you) and rebases.py `agent` (`continue rebase` once, then needs_you).
- manage.md: "except babysitter and rebase (their scripts parse the report)" true per the same functions.

## Mutation checks
None: no test, row, or assertion added or changed.

## Invariant check
Rules agree across agents: upheld. Plugin paths: `${CLAUDE_PLUGIN_ROOT}` usage untouched. No routing change.

## Unverified assumptions
None added. Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: 2b40941318609cc169bd9d58806871f5eb0ca688
