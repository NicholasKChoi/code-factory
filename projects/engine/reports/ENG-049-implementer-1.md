# ENG-049 implementer 1

- Ticket: ENG-049 (reconcile and auto-merge open standalone and docs PRs before a drive's terminal retro)
- Branch: eng-049-retro-pick-reconciles-open-prs
- Tip: ffe20c6c68f0c0a3866c280ea196eec8f3e2be5f (base origin/main c055381)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-049-retro-pick-reconciles-open-prs

## Files touched

- commands/manage.md: Backlog intake (retro bullet, terminal-pick bullet, "A pick other than `run`" exception); `next` step 2 pointers on both `retro` branches; drive table `retro` row covers both branches; post-table paragraph on the retro block scope; new `### Open-PR pass` under Mode: `drive`; Auto-merge names its three callers; babysit exit-0 GREEN log line names the head SHA.
- pipelines/retro.md: Intake line says a pending retro blocks only the milestone pipeline, and a drive first reconciles and auto-merges qualifying open standalone/docs PRs.
- docs/guide.md: driveOnAnswer paragraph, "stops when a milestone closes (retro), after merging the open standalone and docs PRs that qualify for auto-merge."
- CHANGELOG.md: Unreleased entry.

## Spec-gate notes applied

- Bounded wait: `timeout 300 bash "${CLAUDE_PLUGIN_ROOT}/scripts/ci-wait.sh" <host>/<repo> <PR> 30`, foreground, Bash timeout to match; exit 124 or any non-zero means not qualified this pass.
- Babysit skip phrased as single-session only; `drive once` / `drive-loop.sh` passes skip none.
- Logged GREEN evidence names `reports/run-*.md`. To make it readable I changed the babysit exit-0 line from "Record it" to "Record it in the run log as `#<PR> babysit: GREEN at <SHA>`, with the PR's recorded head (`openPRs.<PR>.headSha`)". The babysitter-verdict GREEN path says "as above", so it inherits the same line. This is a logging-format detail, not a change to babysit rules. Review should confirm it is within scope. Without it, no babysit GREEN line names a head, and the logged-GREEN evidence path could never apply.

## Tests

No code changes, so no unit tests were written and there are no mutation checks. Prose only.
- lint (commands.lint, shellcheck present at /usr/bin/shellcheck): pass.
- unit (`python3 -m unittest discover -s bot/tests`): 71 run, OK, 18 skipped (discord.py absent).
- acceptance (`python3 -m unittest discover -s tests/acceptance`): 272 run, OK. I ran it only because the ticket's criterion requires it to pass. No harness file changed.
- codegen, build: not set in REPO.md.
- No pre-existing test edited.

## Doc claims (added/changed sentences and what backs them)

- Open-PR pass "Candidates are the graph rows with `milestone=none` that are `in_review` or `awaiting_merge`... Milestone rows are never candidates": definition, from the ticket's Scope.
- "a standalone or docs PR never stacks (Graph), so it bases on the base branch": manage.md Graph "A standalone task never stacks ... its PR bases on the base branch"; pipelines/docs.md:34 "never stacked, based on the base branch".
- "No Rebases step follows, since no PR stacks on a standalone or docs PR": same source.
- "A `drive once` or `drive-loop.sh` pass is a new session, so it skips none": manage.md Fresh-session loop ("runs each pass as a new headless `drive once` session"); `drive once` "runs a single pass and returns".
- "Exit 124 (checks still pending at the bound)": coreutils `timeout` exits 124 on expiry; ci-wait.sh has no timeout of its own (`gh pr checks --watch`).
- Auto-merge "Three callers consider PRs here: Batch gate step 5 (the PRs that batch opened), babysit GREEN, and the open-PR pass": Batch gate step 5, babysit "On GREEN, merge the PR if it qualifies", and the new section. A grep for other Auto-merge callers in manage.md found only the chore-budget reference, which is a qualification read and not a merge.
- Post-table paragraph "gate-eligible standalone, docs, and debug work still runs while a retro is pending (`next` picks it as `run` or `debug` before `retro`)": `next` step 2 order, where the debug and standalone `run` bullets precede both `retro` branches.
- "the next milestone does not start before the retro": step 2's "No graph row has `milestone=<id>`" branch picks `retro` before `milestone <id>` when the previous retro is due.
- pipelines/retro.md "A pending retro blocks only the milestone pipeline": the same step 2 order plus the open-PR pass.
- docs/guide.md "after merging the open standalone and docs PRs that qualify for auto-merge": the open-PR pass.

## Sweep (files checked, sentences changed)

I grepped `commands/`, `pipelines/`, `agents/`, `references/`, `docs/` and `README.md` for retro, terminal, auto-merge, qualif and milestone close.
- commands/manage.md: changed as listed above. The Pipelines table retro row ("`retro`, which `next` picks at milestone close"), Handoffs ("a terminal pick (the retro at milestone close...)") and `next` step 3 ("stops at terminal picks") stay true and were left unchanged.
- pipelines/retro.md: changed the Intake line. The preamble ("do not run it; ... and end the pass") stays true.
- pipelines/milestone.md:22 and :137 ("`next` picks `retro` ... which a drive leaves to the owner, and the next milestone starts at stage 0") stay true and were not edited.
- docs/guide.md:335: edited (above). Lines 12, 103, 119, 195 and the diagram stay true.
- README.md:5, 35, 41: true (the retro waits at a terminal; merges happen under autoMerge rules). Not edited.
- agents/, references/: no statement about the retro pick, terminal picks, or Auto-merge callers. agents/babysitter.md "Never merges" stays true.

## Invariant check

- Rules agree across agents: the drive table, post-table paragraph, `next` step 2, Backlog intake, Auto-merge, pipelines/retro.md and guide.md all state the same scope (the retro blocks only the milestone pipeline).
- Merging stays gated: the open-PR pass merges only through Auto-merge, under its unchanged conditions, sequence and denied-permission handling. It adds no `gh pr ready` or `gh pr merge` path of its own and launches no gate or babysitter.
- Plugin paths stay portable: the new ci-wait command uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades: no REPO.md field or state format changed, so no migration. The run-log line text is not a state file format; flagged here in case review disagrees.

## Unverified assumptions added

None. The `timeout` exit status 124 is coreutils behavior, not a faked external behavior.

## Out-of-scope findings

- The Auto-merge text "A PR that does not qualify stays draft" is imprecise for an `awaiting_merge` row under `humanReviewSignal: undraft`, which is already ready for review. The open-PR pass says "stays as it is (a draft stays draft)". The ticket keeps Auto-merge text unchanged, so I left it. Candidate backlog item.

## Status

needs_review
