# ENG-155 ticket 7 (re-spec 3)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-155-manage-driver-handoff-and-guide.md`

## Summary

Re-spec of "Route the driver handoff in the manager and document the driver" (commands, high, ~200 LOC,
Depends on ENG-154, now integrated along with ENG-150/152/153). It folds in the four spec gaps from
review 6 and the script-header fix. I read the code at origin/main 7992c24 (`scripts/run-pass.py`
`finish`, `prepare_impl`, `on_suite`, `on_tech_lead`, `ci_wait`, end of `run`) and the branch tip
f98572e (manage.md Driver handoff, Auto-merge, Mode `babysit`, the Graph rules, upgrade.md, init.md,
allow.sh, driver-handoff.py). I decided each gap with the least behavior change:

1. **`ci`/`auto-merge` `done` timing**: these lines are now retired after their routing ends. For `ci`,
   that is when babysit ends: GREEN plus any merge, exit 124, a denied call, or ESCALATE, and the line
   is retired before an ESCALATE's implementer launch. For `auto-merge`, it is when the merge outcome
   is recorded. Before routing, the manager checks the PR is still live: the row is `in_review`,
   `openPRs` holds the PR, and `gh pr view` reports `OPEN`. A line that fails the check is retired
   without routing. This covers a PR that was merged between `merge.sh` and the reconcile, and an
   `auto-merge` line whose PR an earlier `ci` line's babysit already merged. A failed `gh pr view`
   keeps the line for the next pass. The false Open-PR-pass recovery claim is gone. The accepted cost
   is that a repeat may launch a second babysitter on a PR that is still red.
2. **`state` on an `in_progress` row**: the manager reads the row with `graph.sh get`. If it is
   `in_progress`, the manager relaunches the implementer as for `ready`/`rework`, on the recorded
   branch, and retires the line only after that return is routed. A stop before then repeats the
   relaunch, which is the step that was cut short. A row in any other status is retired first with no
   routing, as before.
3. **`return` sentence**: it now names two exceptions: the suite `fail: spec-gap` row the driver
   already set `needs_spec`, and the batch tech-lead rows already `in_review`. I used the mechanical
   text the review gave.
4. **Criterion 7**: the lists only need to gain `driver-handoff.py` and keep what they name at the
   base. Older scripts that upgrade.md omits at the base are out of scope. The branch already meets
   this.
5. **driver-handoff.py header**: Scope 1 states the real rule: an empty field among the first six is
   malformed, and spaces inside the why are kept. A new criterion pins this with a test. I checked it
   against the branch script: a why with two spaces gives `line:`, and two spaces before the why give
   `malformed:`.

Criteria changed: 7, the rewritten 8 (return/when/exits), plus new criteria for the empty-field rule,
`state` routing by row status, and the `ci`/`auto-merge` liveness check and retire timing. All are
tagged `(respec 3)`. I also changed the Scope intro: the dependencies are now integrated, so the
implementer reads their code at origin/main. I added the `gh pr view` state values to Unverified
assumptions and raised the LOC estimate from 180 to 200.

Diagrams: I kept the crossing-components flowchart. I updated the read/act/record flowchart with the
`state` row-status branch, the `ci`/`auto-merge` liveness check, and the new per-kind retire points.

Searches (items 2, 11, 17): no pre-existing test pins the changed text (only the branch's new
`tests/acceptance/test_driver_handoff.py`, which gains the empty-field case). No other agent, pipeline,
or reference states the handoff routing (grep `driver-handoff|Driver handoff` over `agents/`,
`pipelines/`, `references/`). The guide's handoff paragraph (guide.md, pass-driver section) stays at
the guide's level of detail and is not made untrue. No rule exception is added.

Not folded in: review 6's non-blocking notes stand as notes and do not change the spec. They are a
file holding only blank lines that makes `list` exit 0 forever, the repeat idempotency of a
Rework-in-place `return`, the double handoff call in a `drive` pass with pick `run`, and the 0600
temp-file mode.

Lint: `ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main` exits 0 after one
fix (I marked `driver-handoff.py` as new in Scope 2).

Open questions: none. Overlap with other tickets: none found.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-155-manage-driver-handoff-and-guide.md
risk: high
questions: 0
