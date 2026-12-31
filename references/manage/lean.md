# manage.md: Lean passes

Part of the manager prompt, `${CLAUDE_PLUGIN_ROOT}/commands/manage.md`, which the manager reads first (its Reference files section says when to read this file). Its sections, terms, and rules apply here, and a section named here without a file is one of manage.md's or of another reference file it lists.

## Lean

A trailing `lean` on `next`, `run`, or `drive` (so `drive once lean`, and `drive-loop.py --lean`)
runs a low-cost pass: it works only on `low` risk tickets, and within them runs only the steps whose
model (`model.py`, Risk and model choice) is `sonnet` or
`haiku`. It never lowers a model to make a step cheap: a step that resolves to `opus` is deferred,
and its work waits, unchanged, for a pass without `lean`.

- **Picks**: `next` step 2 runs `next.py "$PROJECT_DIR" lean`. It defers a milestone record, an RCA,
  and a `(debug)` item (its `why:` names each), so a lean pass never runs the designer, planner,
  debugger, or retro, and never starts a milestone. Where the plain form prints `continue`, it
  prints `pick: drained` only when no answered board item, no open PR (`checkpoint.json`
  `openPRs`), and no untagged backlog item while the board has a free slot remains; otherwise it
  prints `pick: run` (`why:` names what remains, and the pick is `forced: yes` while an answered
  item remains), so reconcile, answer routing, and triage still
  run. Lean takes the merge rule too, since reconcile launches at most the rebase agent, which a lean
  pass defers when its model resolves to `opus` (Rows), and Auto-merge launches no model agent:
  while a candidate fires it prints `pick: merge` (Mode: `merge`) in place of either, with
  `then: run` or `then: drained`, so it never prints `pick: drained` then. `drained` ends the pass as Drained (Mode: `drive`); in a `drive` it is terminal, and
  `drive-loop.py --lean` starts no session on it.
- **Rows**: only rows whose confirmed risk (after the `strongModelTriggers` and `criticalPaths`
  check) is `low` enter a gate; every other row keeps its status. Reconcile (`run` step 0) still runs
  over every row and PR. Its agent launches are the Rebases rebase agent's, from the reconcile caller
  (`run` step 0.2) and the base-behind caller (step 0.5). A lean pass makes the base-behind caller's
  launch for any row when that agent's model resolves to `sonnet` or `haiku`; when it resolves to
  `opus` the launch is deferred (logged as in Report) and the call's `behind:` line gets result `deferred`,
  so the next pass without `lean` calls the PR again at the same base tip. A non-`low` row that
  reconcile sets to `rework` (a `(rebase)` rework, Rebases) keeps that status and waits for a full
  pass.
- **Tickets**: backlog intake and the ticket stage run, a launch on `opus` deferred as above. A ticket
  that comes out `standard` or `high` stays `draft` for a full pass.
- **Gates on a low row**: the lint spec check, implementer, review, suite, babysitter, and rebase run on
  their usual models; acceptance-test runs or skips as `gate-skip.py` prints, and simplify runs only on `high`; tech-lead runs on
  `sonnet`, since a lean batch holds only `low` rows (Batch gate). A rework that would
  relaunch on `opus` (`--bounce correctness`, manage.md Risk and model choice) is deferred and the row stays `rework`. A
  `tested` low row whose batch would need a row lean does not take waits.
- **Owner questions**: research runs only when its model is `sonnet` or `haiku`; otherwise the
  question goes out at depth `frame`.
- **Report**: log each deferral as `lean: deferred <id or pick> <step> (<model>)`, and list them
  under Needs you as **Deferred (lean)**, so the owner knows what waits for a full pass.
