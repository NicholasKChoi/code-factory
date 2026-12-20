# ENG-250 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-250-batch-py-batch-gate-step-1.md`

Summary: "Add scripts/batch.py to decide Batch gate step 1", Feature, M6, component `scripts`, Risk high (over 250 lines of business logic, and it moves ordering and membership decisions out of the Batch gate), about 320 LOC. It depends on ENG-246 only. Branch is `eng-250-batch-py-batch-gate-step-1`, stacked on the ENG-246 branch.

The ticket specifies `batch.py order` and `batch.py members` by line form, exit code and caller action. It folds in the DQ3 amendment: `sync <id> <branch> [<dep id>...]`, and the manager passes each stopped id as `--stopped`. It also rewrites manage.md Batch gate step 1 and Recorded PR head, with `batch-risk.sh` kept as the Risk pointer. The criteria cover:
- head fill, including the non-candidate dependency, a present head never overwritten, and a non-OPEN or failing `gh`
- bottom-up `sync` lines and their dependency ids
- new, update and skip
- in-memory bottom-up skip propagation, with the design's sample stack
- base-only
- `dep-stopped`, `dep-status`, `dep-moved` and `dep-open`
- missing checkout, all skipped, repeat call unchanged, cycle and malformed state (exit 2, nothing on stdout)
- a gh-stub test that only `gh pr view` is called
- two review-read prose criteria for the manage.md rewrite and the doc sites

Diagram: one Mermaid flowchart (read, decide, act) because the change moves a decision out of a core control loop.

Doc sites listed in Scope: manage.md Auto-merge Head pin, Risk and model choice, and the step 2 to 5 sentences that name what step 1 decides; `agents/tech-lead.md` (the sync statement, check only); `docs/guide.md` BATCH row; the `commands/upgrade.md` missing-rule list; `commands/init.md` base-group list, if the search finds one.

Open questions: none. DQ3 is settled as the design now states it.

## Rules I derived from the prose and the design (the test pins them)
- `dep-stopped <id>` names the stopped candidate, the lowest id when several.
- `<base>` is the branch of the nearest member or base-only dependency below, else `baseBranch`. The design leaves the multi-dependency case open.
- Missing checkout counts as stopped, per the design.
- A candidate without a recorded head is an update.
- `FACTORY_DIR` is `PROJECT_DIR/../..`, as `babysit-start.sh` does.

## Overlaps and lint
- `ticket-lint.py` prints a `sibling-overlap` warning for ENG-247, ENG-248, ENG-249, ENG-251 and ENG-254. They stand on purpose. Plan section ownership gives each ticket a different section of `commands/manage.md`, and the plan treats it as a hub file. The shared `docs/guide.md`, `agents/tech-lead.md`, `test_allow_coverage.py` and `test_load_budget.py` entries are one-line doc edits or a check-only run. The rebase agent resolves them.
- If the manager wants them serialized, ENG-247 is the closest (the step 1 and step 2 to 4 boundary, plus `agents/tech-lead.md`). Its sentences that name what step 1 decides are listed in this ticket's Scope.
- `scripts/run-pass.py` has its own fast-path batch selection (the ENG-153 rule). It is left out of scope: it keeps its rule, and moving it onto `batch.py` would be a later ticket.
- Two lint warnings, `review-only`, stand on criteria 9 and 10. They are prose (manage.md and doc text) and keep the review-checked form; the code behaviors have test criteria.
- Not run: scratch checkout. I read `origin/main` with `git show` and made no mutation checks, since all criteria are new behavior.
- Plugin script calls: no `checkout.sh scratch` was used, so nothing to remove.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-250-batch-py-batch-gate-step-1.md
risk: high
questions: 0
