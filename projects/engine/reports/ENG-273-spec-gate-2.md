# ENG-273 spec-gate report 2

Read at `origin/main`. ENG-264, ENG-266 and ENG-268 are all integrated, so no dependency-branch reads were needed. No scratch checkout was made.

## Checks run

- `ticket-lint.py` reports no errors.
  - The path warnings are all for files the ticket creates or names as unchanged: `models/graph.json`, `test_graph_model.py`, `graph.py`, `ARCHIVE.md`, and `allow.sh` (named in the Scope text for the allow port).
  - The `sibling-overlap` warnings are judged under Notes.
- **Grounded scope.**
  - Every `graph.sh` mention I grepped at the base is covered by Scope item 3 or deliberately excluded. This covered `scripts/`, `tests/`, `commands/`, `agents/`, `pipelines/`, `references/` and `templates/`. `migrations/` is excluded in the ticket.
    - Prompt and template mentions: `agents/tech-lead.md:198`, `commands/manage.md` lines 386, 401 and 644, `pipelines/debug.md:30`, `references/manage/rework.md` lines 18 and 95, and `templates/TASK-GRAPH.md` lines 6 and 7.
    - Shell callers: `babysit-start.sh` lines 23, 103 and 104, `checkout.sh:784`, `rebase.sh` lines 42, 325 and 326, and `merge.sh` lines 35 and 76.
    - Python callers: `automerge.py:41`, `control.py` lines 200 and 203, `driver-handoff.py` lines 49, 156 and 159, `gate.py` lines 80 and 217, `rebases.py` lines 79 and 585, `reconcile.py` (docstring and lines 346 and 348), `refresh.py` lines 49 and 52, `rework.py` (docstring and lines 315 and 318), `run-pass.py:106` and `runlog.py:14`.
  - `fixture.run` picks the interpreter by file extension, so `scripts/graph.py` runs under Python with no helper change. `fixture.add_row` is named in Scope item 3.
- **Behavior ported.** I read `graph.sh` in full against Scope item 2 and the model list in Scope item 1. Every awk and shell branch (fence handling, last `status=` wins, last duplicate row wins, the `\|` handling, and the order of the argument checks) appears in the list of cases.
- **Existing tests.** A search of the `allow` tests found no case broken by deleting `graph.sh`.
  - `test_allow.py` lines 259–298 use a temp scripts dir or the rule table.
  - `counterparts` in the archived-`allow.sh` comparison tests `os.path.isfile` for the `.sh` at the current tree, so the bash rule drops out on both sides once the file is gone.
  - `test_python_allow_rules_migration.py` uses `graph.sh` as input data only.
  - The stubs and the `test_reconcile.py` shim in Scope item 3 match the base (`test_run_pass.py` lines 885, 977 and 1304, and `test_reconcile.py:208-218`).
  - `test_checkout_model.py:152` is the "model test another port ticket added" case the ticket names, and the `fixture.py` helper at line 135 is covered.
- **Risk.** `high` is correct: the change edits the `checkout.sh` `read_rows` call, which is a criticalPaths symbol.
- **Hotspots.** Each has a failing-test criterion.
  - The rework guard has criterion 5: last `status=`, code fences, and a missing id.
  - Duplicate-id handling has criterion 6.
  - Edit-in-place through a symlink, and a failed command leaving the file unchanged, have criterion 7.
  - Invalid UTF-8 and a missing trailing newline have criterion 4.
  - The awk `-v` escape quirk has criterion 3.
  - The `checkout clean` unreadable-graph path has criterion 8.
- **Open questions.** `none`.
- **Rule exceptions.** The "except message text" clauses refer to test assertions, not to a rule. The one rule statement, "graph.sh refuses a `|`", is listed and edited in `commands/manage.md` and the template.
- **Input validation.** Not applicable: the arguments are a flat `col=value` form checked by hand, as at the base.

## Notes

- **Sibling overlap.** The lint warns that ENG-273 shares files with ENG-269, ENG-270 and many other port tickets. I judge this safe in parallel.
  - The shared edits are one-line interpreter or message changes in files that the later port tickets replace whole, and hub-style prompt and test files.
  - ENG-283, ENG-284 and ENG-285 already depend on ENG-273. Conflicts elsewhere are mechanical for the rebase agent.
  - The ticket could say this in one sentence, but it is not a gap.
- **Criterion 8 wording.** "Each exits as at the base with a message that names `graph.py`" does not fit `checkout clean`. Its message, `cannot read rows of <file>`, is unchanged and does not name the script, and the criterion's next clause correctly gives that message. The implementer should read the "names `graph.py`" clause as applying to `babysit-start` and `rebase`.
- **Scope item 3, `test_allow.py` claim.** The claim that a search of `test_allow.py` found "no graph-specific case" is imprecise. It has graph-specific cases, but they use temp dirs or input data and are unaffected. Nothing needs to change.
- **Message assertions.** Existing tests cover the `babysit-start` and `rebase` unreadable-graph paths by exit status only (`test_rebase.py:494`, `test_babysit_start.py:165`). The new criterion on the `graph.py` message text means the implementer adds an assertion to those tests.

## Verdict
verdict: READY
