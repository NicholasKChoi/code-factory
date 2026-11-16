# ENG-036 research 1: do the gates re-run after `checkout.sh task` replays rework onto a moved origin?

Depth: high. Board item filed (see end).

## Question

When the new replay in `checkout.sh task` moves a task's tip after review, acceptance-test, and the
batch gate passed it, does any gate run again on the new tip before tech-lead's update push, or is
CI on the PR enough?

What changes with the answer: the text of manage.md Batch gate step 4 (and possibly where the sync
sits in the batch), tech-lead.md step 3, the Rework in place delta rules, and the extra agent runs
per affected task.

## Facts

Where the tip moves and who already checked what:

- The ticket puts the sync in Batch gate step 4, right before tech-lead, after simplify and suite
  (tickets/ENG-036-...md Scope, 4th bullet). So as specified, the replayed tip has had no suite run.
  Tech-lead itself is launched after the sync, so it reads the new combined diff either way
  (commands/manage.md:782-786; agents/tech-lead.md:21-30).
- Origin moves for two reasons: the rebase agent force-pushes a rewritten branch after a lower PR
  merges, and the babysitter pushes a FIXED commit (commands/manage.md:836-841, 863-864). The rebase
  agent runs nothing: "Never run builds; CI validates" (agents/rebase.md:58). So the moved-origin
  content is already trusted to CI alone today; that is the precedent for "no rerun".
- What CI does not cover: acceptance specs. "no other gate runs acceptance specs" (commands/manage.md:439-441).
  In this repo CI runs lint, unit, and acceptance (.claude/code-factory/REPO.md:116-118), but other
  repos the plugin drives may not run end-to-end specs in CI.
- After an update push: babysit (default true, templates/REPO.md:57) waits on CI on the pushed head and
  routes a scoped failure to rework, which reaches the PR only through another tech-lead update
  (commands/manage.md:858-867). Auto-merge requires every gate passed and, with `requireChecks`
  (default true, templates/REPO.md:77), green CI on the current head (commands/manage.md:816-824).
  So under defaults a broken replay is not merged; it costs a red PR and a rework round.
- Rework in place already re-runs passed gates in delta mode on `git diff <approved-tip>..HEAD`
  (commands/manage.md:534-537; agents/review.md:33-38). After a replay that diff includes all of
  origin's move (another PR's merged code or the babysitter's fix), not just the task's change, so a
  delta review would re-read foreign code.
- Invariants: "Rules agree across agents" binds whichever answer to be stated the same way in
  manage.md and tech-lead.md (INVARIANTS.md:16-20). "Merging stays gated" (INVARIANTS.md:34-37) is
  untouched by every option: none adds a push or merge path. PROJECT.md Decisions is empty
  (projects/engine/PROJECT.md:33-37).

## Experiment (scratch, /tmp/eng036-exp/run.sh)

Origin at an approved tip; a local rework commit adds `check.py` calling `helper()`; another clone
pushes a commit to origin renaming `helper` to `helper2`. Then `git rebase origin/feat` on the local
branch:

- rebase exit 0, no conflict;
- `git range-diff` of the task's own commits: `1: 210dade = 1: 576ecdd` (patch identical);
- `python3 check.py` on the replayed tip: ImportError, broken;
- `git diff --stat <approved>..HEAD`: 3 files, of which 2 are origin's move (what a delta review reads);
- the plain push is accepted as fast-forward.

Load-bearing claims checked: (1) a clean replay with an unchanged own patch can still be broken, and
only running the code finds it; (2) range-diff tells whether the task's own change came out
different, so it is a cheap trigger for re-review; (3) delta-mode review would read foreign code.

## Options

- **A. Tests only, sync before the suite** - run the sync for update tasks at Batch gate step 1
  (before simplify and suite) instead of step 4, so the batch's existing suite run and tech-lead see
  the replayed tip; if the tip moves again by step 4, re-run suite once. Re-run review (delta) only
  when `git range-diff` shows the task's own commits changed (`!`), and acceptance-test only if
  review then finds the task's tests touched. - Cost: usually zero extra runs (suite already runs);
  one suite rerun in the rare mid-batch move. Catches the experiment's break before any push. -
  Rules out nothing. Needs a scope tweak to the ticket (step 1 instead of step 4). - Conflicts: none.
- **B. No rerun; CI on the PR is enough** - keep the sync at step 4, push, let babysit and
  requireChecks catch a break. - Cost: zero runs; matches the rebase agent's existing trust in CI.
  Risk: a broken head lands on the PR (red PR, then a rework round and another update push); in a
  repo whose CI skips acceptance specs, those go unchecked on the combined code; with `babysit`
  false or `requireChecks` false the break reaches the owner unflagged. - Conflicts: none, but it
  leaves the "every gate passed it" auto-merge condition (manage.md:821) technically true of an
  older tip.
- **C. Full rerun** - treat a replay like a rework: review and acceptance-test in delta mode plus
  suite on the new tip. - Cost: two extra agent runs per affected task, and the delta diff includes
  origin's whole move (another PR's code), so review re-reads code its own PR already reviewed;
  likely false findings outside the task. - Conflicts: none; overlaps the rebase agent's role.

## Recommendation

A. The experiment shows a clean, patch-identical replay can still break, and only tests catch it;
placing the sync before the suite the batch already runs gets that check for free, while re-review
adds nothing when the task's own change is unchanged.

## Unknowns

- How often origin moves mid-batch (between step 1 and step 4): unmeasured; it decides how often
  A's extra suite rerun happens. The manager's run logs would show it.
- Whether a clean (non-conflicting) `git rebase` can produce a `!` (changed) range-diff entry in
  practice beyond context shifts: not tested here; A treats any `!` as a re-review trigger, so
  the answer only affects cost.
- Whether the ticket agent prefers to keep the sync at step 4 and add a suite run there instead of
  moving it: equivalent safety, one more suite run each time. A design detail, not an owner call.

## Sources

- tickets/ENG-036-checkout-task-replay-local-commits-onto-moved-origin.md (Scope, Open questions)
- commands/manage.md:412-422 (Gate order), 439-441 (acceptance specs only run by acceptance-test),
  521-537 (Rework in place, delta mode), 753-812 (Batch gate), 816-824 (Auto-merge), 836-841
  (Rebases), 858-867 (babysit verdicts)
- agents/tech-lead.md:18-30, 78-86 (update tasks, plain push sentence)
- agents/rebase.md:35-44, 58 (rebase replays, never runs builds)
- agents/review.md:33-38 (delta mode reads `<approved-tip>..HEAD`)
- .claude/code-factory/REPO.md:71, 88-91, 116-118; templates/REPO.md:57, 75-77
- .claude/code-factory/INVARIANTS.md:16-20, 34-37
- projects/engine/reports/batch-ENG-011-ENG-011-tech-lead-1.md:35, 46 (the stall found)
- Experiment: /tmp/eng036-exp/run.sh (output quoted above)
