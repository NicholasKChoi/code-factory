# ENG-072 ticket 5 (re-spec 4)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-072-needs-spec-routing-latest-reports.md

ENG-072, "Decide a needs_spec row's route from its latest reports, and keep pending gate gaps in an owner-answer re-spec" (Bug, scripts, Risk high, about 80 business LOC, one unit, Depends on ENG-073). This re-spec closes review 1's NEEDS_SPEC gap, which was that parallel research launches for one id and agent all got the same report path. It applies the manager's option (a).

- Context contract: the new form is `report <id> <agent> [count]`. It prints `count` consecutive paths, one per line. The default is 1, and the first path matches the one-path form. Launches in one parallel set that share an id and an agent use a single call, and the k-th path goes to the k-th launch. Launches with different agents may tie on `n`, which is harmless.
- Exit codes: a bad count (`0`, negative, or not a number) exits 2 with stderr output and empty stdout. The other exit-2 usage cases are now listed too: an empty id or agent, an id or agent containing `/`, and extra arguments.
- Failure rule: if `report` exits non-zero, prints nothing, or prints fewer lines than there are launches, none of those launches runs.
- The high-risk table has two new rows: the count form, and the `-` prefix id case.
- Scope:
  - The branch `eng-072-needs-spec-routing-latest-reports` (tip 6f718ae) is the base to extend.
  - The next.sh header gets the count in its usage and exit lines.
  - The manage.md Files paragraph gets an exception to the "right before each launch" rule for parallel sets.
  - The Owner questions research paragraph calls `report <id> research <number of decision questions>` once.
  - `test_next.py` gets count cases, bad-count cases, the review's usage-error rows (empty id or agent; extra arguments to `gaps`, past the count, and to the one-argument form), and an `ENG-1-2-x-9.md` name-rule row.
  - `test_manage_next_calls.py` checks that the Owner questions research launch uses the count form and the k-th-path rule.
- `-` prefix id: this is a one-line change, so it is in scope. In `numbered`, the kind group narrows from `(.+)` to an agent-name form (a lowercase letter, then lowercase letters and `-`). I checked that regex in python:
  - It rejects `ENG-1-2-x-9.md` for `ENG-1` and `batch-ENG-1-ENG-3-simplify-2.md` for `batch-ENG-1`.
  - It still accepts `spec-gate`, `stale-body`, and `acceptance-test`.
  - An extension segment that starts with a lowercase letter is explicitly out of scope, because no id scheme produces one.
- Criteria 3, 4 (new), 6, 7 and 8 are tagged `(respec 4)`. Out of scope now also lists the rejected options (b) and (c).

Tag number: the manager asked for `(respec 5)`, but the ticket had three Re-spec sections, and the rule and ticket-lint both require the next section to be `Re-spec 4`. So the tags are `(respec 4)`. The 5 is this report's file number (ticket-5).

ticket-lint: clean (rc 0).

Diagrams: unchanged. There is a cross-component flowchart and the needs_spec state diagram.

Open questions: none.

Overlap: none new. origin/main has moved to fc8d420 since the branch base f5133df, so the rework rebases first. The ENG-073 `next.sh *` allow rule already covers the count form.

No scratch checkout was used. I read the branch tip with `git show` in the task checkout.
