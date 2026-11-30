# ENG-205 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-205-review-only-data-is-runnable.md

Summary: "Say that data in a source file is runnable where the review-only exception is stated". Component scripts, about 10 lines, Risk standard. Depends on ENG-203, ENG-179, and ENG-196, kept as they were. I changed the Type from Chore to Bug (Milestone none), because Scope changes owner-visible script output: the `review-only` message printed by `spec_checks` in `scripts/ticket-lint.py`. That message misleads ticket writers today.

Context now covers:
- **Cause:** the script message, its header docstring paragraph, `agents/ticket.md` Write, and `agents/spec-gate.md` item 2 all let a criterion on "text no test can run" stay review-checked. None of them says that data held in a source file is runnable.
- **Why it was missed:** the `review-only` tests in `tests/acceptance/test_ticket_lint_spec.py` check only the warning code and line. Spec-gate item 2 has the same wording, so the gate catches the case only by the reviewer's own judgment.
- **Docs line:** `Docs: scripts/ticket-lint.py header docstring, review-only paragraph`. That docstring is the script's usage doc. `docs/guide.md` only lists the script in a table.

Criteria:
1. (respec 1) A regression test that fails at the base. It fails unless the printed message states that data in a source file is runnable and needs a test, and that a completeness criterion fixes the set's size and boundary cases in Scope. It no longer pins the word "data".
2. (respec 1) An input-scenario criterion for the prose sites: a review-checked criterion that a list in a TypeScript file covers a whole real-world set. The implementer's report must record each base sentence and its changed sentence.
3. Unchanged: the set of criteria that trigger `review-only` stays the same.
4. Unchanged: no INVARIANTS.md regressions.

Scope also covers:
- **New test:** Scope now names `tests/acceptance/test_ticket_lint_spec.py` for the regression test.
- **Wording that stays:** the "(a prompt, a config, a doc)" text in the `high`-risk bullets stays as it is: `agents/ticket.md` "Logic a reviewer would have to check by eye" and `agents/spec-gate.md` item 16. That text is about decision logic, and the new sentence must not contradict it.

Launch Type: Chore. Written Type: Bug. What forced it: Scope changes the `review-only` warning message, which is owner-visible script output, and that message is wrong today.

Self-check: skipped, because the ticket is `standard` risk and spec-gate runs it. I did run the searches behind items 2, 11, and 17:
- **Tests:** only the `review-only` tests in `tests/acceptance/test_ticket_lint_spec.py`. They check the code and line, so they keep their assertions.
- **Docs and rule statements:** across agents, commands, pipelines, references, templates, docs, and README, only the four sites in Scope state the carve-out.
- **Same wording elsewhere:** the `high`-risk "a config" bullets are a different rule, noted in Scope.

Lint (`--graph`, `--spec` against origin/main): no errors and no warnings. My first draft named `README.md`, `docs/` and `docs/guide.md` in backticks as places I had searched. That produced sibling-overlap warnings against many tickets, so I removed the backticks.

Diagrams: none (single component, outside the core control loop).
Open questions: none.
Overlap: ENG-203 edits the `sibling-overlap` paragraph of the same docstring and is already in Depends on. ENG-179 edits `agents/ticket.md` Write; I checked its branch tip, and the carve-out sentence is still there.
Scratch checkouts: none.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-205-review-only-data-is-runnable.md
risk: standard
questions: 0
