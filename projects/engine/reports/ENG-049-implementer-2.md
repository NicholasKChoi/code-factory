# ENG-049 implementer 2 (Rework 1)

- Ticket: ENG-049-retro-pick-reconciles-open-prs
- Branch: eng-049-retro-pick-reconciles-open-prs
- Tip: 06cc700943c43e31ae010bac43f3b847dee44ea7
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-049-retro-pick-reconciles-open-prs
- Base: origin/main at 9960960. The branch was rebased onto it first: origin/main had gained 9960960
  (Final summary stale-body sweep) after ffe20c6 was cut, and the old branch diff reverted that
  change. The rebase was clean; the rebased ffe20c6 is 06cc700's parent.

## Files touched (this pass)

- commands/manage.md: Open-PR pass checks bullet (headRefOid, GREEN matching, babysit-true gate),
  gates bullet (`not auto-merged:` never open), step 5 log form, phase names.
- pipelines/retro.md: Intake line made conditional on open standalone or docs PRs.
- CHANGELOG.md: Unreleased entry updated to the corrected behavior.
- Ticket: Rework 1 checklist boxes ticked.

## Required fixes

- [x] Checks bullet, current head: `headRefOid` from `gh pr view <PR> --json headRefOid` read in the
  pass; recorded head never taken as current; GREEN counts only when `headRefOid` equals the recorded
  head and a run log holds `#<PR> babysit: GREEN at <SHA>` with that SHA; otherwise the bounded
  `ci-wait.sh`. Kept: exit 0 on current head, `timeout 300 bash "${CLAUDE_PLUGIN_ROOT}/scripts/ci-wait.sh" <host>/<repo> <PR> 30`,
  matching Bash timeout, exit 124 or any non-zero means not qualified this pass, later pass rechecks.
- [x] `ci-wait.sh` only when `REPO.md` `babysit` is true; with `babysit` false a candidate with no
  logged GREEN at its current head does not qualify (step 5, Needs you). Mode: `babysit` "never
  watches CI on its own" and `templates/REPO.md` comment untouched (`git diff origin/main` names
  neither line; templates/ not in the diff).
- [x] Step 5 logs `needs-you: #<n> not auto-merged: <reason>`; step 3 gates bullet says that line is
  never open and the conditions are re-checked.
- [x] pipelines/retro.md conditional wording.
- [x] Sweep re-run; CHANGELOG updated.

Optional item done: phases named (`reconcile`, `open-pr #<n>`).

Spec-gate 3 notes:
- Babysit GREEN line names PR and SHA: manage.md Mode: `babysit`, Exit 0 bullet, logs
  `#<PR> babysit: GREEN at <SHA>` with the recorded head; the Open-PR pass checks bullet matches on
  that exact form. Criterion-level check: satisfied.
- Babysit skip before evidence: already step 2 (Skip in-flight babysitting), ahead of step 3
  (Auto-merge evidence). No reorder needed.

## Doc claims (added or changed this pass)

- manage.md Open-PR pass: "A `needs-you: #<n> not auto-merged: <reason>` line (step 5) is never open:
  this step re-checks the conditions instead of reading it as a stop" - the open rule (Stale PR body)
  covers only stale-body lines; this sentence is the carve-out the ticket specifies.
- "The current head is the `headRefOid` from `gh pr view <PR> --json headRefOid`, read in this pass;
  the recorded head ... is never taken as the current head, since a push made outside the factory
  leaves it stale." - recorded head is written only by factory paths (Batch gate, Rebases, babysit
  FIXED).
- "a run log ... holds a `#<PR> babysit: GREEN at <SHA>` line (Mode: `babysit`)" - Mode: `babysit`
  Exit 0 bullet writes that form.
- "With `babysit` false the pass runs no `ci-wait.sh`, so a candidate with no logged GREEN at its
  current head does not qualify (step 5)." - follows from the two-source list above it.
- Step 5 "logged as `needs-you: #<n> not auto-merged: <reason>`".
- "under phases `reconcile` and `open-pr #<n>`" - manage.md Lock section's `$L phase` rule.
- pipelines/retro.md: "in a drive with open standalone or docs PRs, the pass first reconciles and
  auto-merges those that qualify (manage.md Mode: `drive`, Open-PR pass), then ends; with none, it
  reconciles nothing extra." - Open-PR pass: "With no candidate, the pass is intake, then the end".
- CHANGELOG entry: restates the above.

## Sweep (commands/, pipelines/, agents/, references/, docs/, templates/, README.md)

Grepped for retro pick, terminal, milestone close, auto-merge, ci-wait, CI watching, babysit false.
Checked and left unchanged (still true):
- pipelines/milestone.md:137 "`next` picks `retro` (`retro.md`), which a drive leaves to the owner,
  and the next milestone starts at stage 0" - retro still never runs in a drive.
- commands/init.md:77 "whether the factory should watch CI on the PRs it opens" - pass runs
  ci-wait only with babysit true.
- commands/init.md:83, commands/upgrade.md:28 (auto-merge needs permissions) - unchanged behavior.
- templates/REPO.md:57 babysit comment ("false leaves CI on open PRs entirely to humans") - true.
- templates/QUESTIONS.md:29 Handoffs (a retro) - true.
- docs/guide.md:117-119 table, :195 retro row, :227 babysitter row ("off with babysit: false"; pass
  launches no babysitter) - true.
- docs/guide.md:335 (changed in ffe20c6) "after merging the open standalone and docs PRs that qualify
  for auto-merge" - true, vacuously with none.
- README.md:35-55 retro at a terminal - true.
- agents/retro.md, agents/tech-lead.md descriptions - no claim about drive picks.
- references/: no hit.
Changed this pass: pipelines/retro.md Intake line (above). No other sentence changed.

## Tests and checks

- No code; no unit tests written, no mutation checks applicable (prose only).
- lint (REPO.md commands.lint, shellcheck present at /usr/bin/shellcheck): pass.
- unit: 71 run, OK (18 skipped, discord.py absent).
- acceptance: 272 run, OK (run once because the ticket's criterion names it).
- codegen, build: not set.
- Bug ticket regression test: none exists; the ticket states the pick logic is prose with no test.

## Invariant check

- Rules agree across agents: the Open-PR pass, Auto-merge callers, Mode: `babysit` GREEN line, and
  retro.md agree on the format and conditions; the babysit-false statements stay true.
- Merging stays gated: the pass merges only through Auto-merge's unchanged conditions; checks now
  require evidence at GitHub's current head; no gate or babysitter launches from the pass.

## Unverified assumptions added

None beyond those already on the ticket.

## Out-of-scope findings

None.

## Status

needs_review
