# ENG-256 ticket report

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-256-manage-callers-call-merge-qualify-open.md`

Branch (manager creates): `eng-256-manage-callers-call-merge-qualify-open`, stacked on the ENG-252 branch.

## Summary

Title: Make Batch gate step 5, babysit, Open-PR pass, and Final summary call merge.sh qualify and merge.sh open. Component `commands`, Type Chore (launch Type kept: the callers act on the same decisions, only the deciding moves to the script), Milestone M6 (criteria M6.3, M6.6), Risk standard, Depends on ENG-252, LOC 0 (prose only, net shrink at least 4,000 bytes across the four passages). It is prose only, with no test asserting wording; the criteria are review-checked.

Scope covers four passages of `commands/manage.md`:
- Batch gate step 5.
- Mode babysit, On GREEN and the checks-evidence restatements around it.
- Open-PR pass steps 3 to 5.
- Final summary Needs you decline rule, which calls `merge.sh open` only when `maxMergeRisk` is set (S3).

Criteria cover:
- one `qualify` call per PR, with the caller word and exit routing;
- no restated rules;
- the checks-evidence calls keep their bounds, exit 5 handling, and denial handling, with every non-zero exit passed to `qualify`;
- the Final summary rule;
- labels other sections cite still resolve;
- the byte shrink;
- Chore no-behavior-change.

Diagram: one flowchart (caller to `qualify` to `run` or log, and Final summary to `open`). I read the ENG-252 ticket only; ENG-252 has no branch yet, so its end state is taken from its Scope. The base prose was read from `origin/main`.

## Open question

- `designer:` What does Batch gate step 5 pass as `<checks>` with `requireChecks` true when no checks call judged that PR's head in the session? The Mode `next` `auto-merge` handoff route reaches step 5 with none. The base prose is silent. The options are a new `checks-evidence.sh` call (a behavior addition) or `1:no current head` (declines `no-head`). The step 5 prose cannot be finished until this is answered.

## Things the manager must act on

- **After-merge `reconcile.py run`**: the design and DQ4 say the manager calls it after each `merge.sh run` exit 0. I left it out of scope. `reconcile.py` does not exist until outline F's ticket (no ticket yet), and ENG-252 keeps the Auto-merge exit 0 bullet unchanged. Open-PR step 4 therefore keeps pointing at `run` step 0 (Merges). The F ticket must own switching Auto-merge exit 0, Open-PR pass step 4, and Batch step 5/babysit's reconcile wording to `reconcile.py run`, or D2 should depend on F.
- **Stale PR body bullet**: its "Auto-merge considering a PR" bullet (owned by ENG-247) stays true, since the check now runs inside `qualify`, so I left it alone and added no dependency on ENG-247.

## Lint

`ticket-lint.py --graph --spec` printed no errors. It printed 27 `sibling-overlap` warnings and one `open-question` warning.
- The overlaps are ENG-247, 248, 249, 250, 251, 253, 254 and 255, all naming `commands/manage.md` or the shared test and script files.
- They stand because the M6 plan's Section ownership table gives each outline separate manage.md passages, and the rebase agent resolves hunk conflicts. D2's passages are not edited by any of them.
- ENG-256 does not depend on ENG-247 or ENG-250 even though they edit nearby Batch gate steps.
- The `open-question` warning is the designer question above.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-256-manage-callers-call-merge-qualify-open.md
risk: standard
questions: 1
