# ENG-006 review 3 (delta mode)

Branch eng-006-rewrite-checkout-statements, tip d326a76, base main (f3db81b). Reviewed `18c9748..d326a76`
(6 files: agents/discovery.md, commands/init.md, commands/manage.md, pipelines/discovery.md,
references/common.md, tests/acceptance/test_checkout.py) against Rework 2's Required fixes and the
re-spec 3/4 Scope items and criteria. Test files diffed across the whole branch (`origin/main...HEAD`):
only the new test is added; no pre-existing test changed.

## Verdict: REQUEST CHANGES (one text-only finding)

## Blocking findings

1. `CHANGELOG.md:31-37` - contract (text) - The ENG-006 entry does not mention that discovery now
   takes an optional `PROJECT_DIR` and that `/code-factory:init`'s first discovery skips the lint-drift
   check. On main, `agents/discovery.md` ran lint drift in a detached worktree on every run, init's
   included. After this branch, init's first `standalone` report has no lint-drift result
   (commands/init.md:181-182, pipelines/discovery.md:58-60, agents/discovery.md:75-77). The owner
   sees that change, and CLAUDE.md says to add each change to `## Unreleased`. Direction: replace the
   entry (CHANGELOG.md lines 31-37) with exactly this text:

   "- Every agent, `commands/manage.md`, the debug pipeline, `references/common.md`, and `docs/guide.md`
     now make and remove checkouts only with `scripts/checkout.sh`, never `git worktree`: implementer
     and docs run `checkout.sh task` on every pass, gate agents work in named scratch checkouts they
     remove after their report, and the manager runs `checkout.sh clean` at the start of `run`,
     `drive`, and `babysit`. common.md's `Worktree safety` section is now `Checkouts`. tech-lead diffs
     and pushes the batch's branches from its own scratch checkout with a plain `git push`, and never
     force-pushes. The discovery scanner takes an optional `PROJECT_DIR`, which the manager passes,
     and makes its lint-drift scratch checkout under it. `/code-factory:init`'s first discovery passes
     none, so that `standalone` run skips the lint-drift check and says so in its report."

   Facts kept from the current entry: the files listed (every agent, manage.md, the debug pipeline,
   common.md, guide.md); only `checkout.sh`, never `git worktree`; implementer and docs run `task` on
   every pass; gate agents use named scratch checkouts and remove them after their report; `clean`
   runs at the start of `run`, `drive`, and `babysit`; the `Worktree safety` section is renamed to
   `Checkouts`; tech-lead diffs and pushes from its own scratch with a plain `git push` and never
   force-pushes. The added sentences match agents/discovery.md:11-12 and 75-77,
   pipelines/discovery.md:29-30 and 58-60, and commands/init.md:181-182.

## Rework 2 Required fixes

- Discovery gets `PROJECT_DIR`: landed. pipelines/discovery.md:29-30 (step 1 passes "your
  `PROJECT_DIR`"); agents/discovery.md:11-12 (marked optional, init passes none) and 75-77 (with
  none: no `checkout.sh` call, check skipped, report gives the reason); commands/init.md:181-182;
  pipelines/discovery.md:58-60 (First runs); manage.md:443 (names table row). Pass.
- Simplify brief uses `git merge-base`: landed (manage.md:738-744). The order is merge-base, then
  `checkout.sh fetch`, then `rebase --onto <lower> <fork point SHA> <upper>`, with the SHA written
  out. That is the same order as the test (test_checkout.py:906-910). Pass.
- New test `test_simplify_rebase_up_sequence_keeps_upper_commits`, with two rows: added
  (test_checkout.py:894-916). The implementer's report records the acceptance run (234 OK, 1
  expected failure that was already there) and three mutation checks. Per the review rules, I did not
  run acceptance. Pass.
- common.md exit-2 example and tech-lead batch name: common.md:81 no longer gives a task checkout as
  an example. manage.md:754-755 names the batch `<first id>-<last id>` and the scratch
  `tech-lead-<first id>-<last id>`. The names table's `tech-lead-<batch>` row (manage.md:436) uses
  `<batch>`, which manage.md:429 defines as `<first id>-<last id>`. That matches tech-lead.md:20-21.
  Pass.

## The implementer's spec note: the "fails with `rev-parse eng-1`" clause

Decision: **non-blocking**. This is not NEEDS_SPEC: the brief is correct, and nothing needs an owner
decision. The manager should correct the ticket's reasoning when it next edits the ticket.

- The implementer is right. `git rebase --onto X <U> B` replays the commits reachable from B and
  not from U. When U is the new lower tip N, the commits reachable from both N and B are exactly the
  ancestors of merge-base(N, B). So `N..B` and `merge-base(N,B)..B` are the same set of commits, and
  the two sources give the same rebase every time (with linear history and one merge base). That
  includes a rewritten lower branch, where both give the same wrong result. Re-spec 3 says that
  after a `task` re-fetch "the rebase is a no-op". That is wrong: `rebase --onto eng-1 <new tip> eng-2`
  still replays `upper`. The implementer's mutation 1 confirms it.
- So no inputs can make the outcome assertions (`log eng-1..eng-2 == ["upper"]`, eng-1 an ancestor
  of eng-2) tell the two sources apart. The literal clause still holds through
  `assertEqual(old, fork)` (test_checkout.py:907). With `rev-parse eng-1`, row 2 gives the new tip,
  which is not `fork`, so the test fails. That assertion is not vacuous either: it fails if a `task`
  rerun rebased or reset eng-2 onto the new eng-1. The test can fail for real reasons: mutations 2
  (fetch does not update) and 3 (`task` does not re-fetch the base) each fail a row.
- Criterion verdict: pass, with the caveat above.

## Acceptance criteria (delta: tagged respec 3 / respec 4, plus touched ones)

- (respec 3) Simplify brief order, merge-base source, SHA written out, `cat-file -e <sha>^{commit}`
  (manage.md:850): pass. The test passes both rows according to the implementer's record, and it fails
  with `rev-parse` only through the `old == fork` assertion (see above): pass with that caveat.
- (respec 4) Discovery launch passes `PROJECT_DIR`; agent lists it as optional; scratch and remove
  use `"$PROJECT_DIR"` and `discovery-lint`; the names table agrees (ref `origin/<baseBranch>`, no task
  branches); init step 5 and First runs say none is passed, and with none there is no call and the
  report says why: pass. The milestone scanner's first launch (pipelines/milestone.md:77-78) reaches
  no `checkout.sh` call, so "every launch that reaches a call passes `PROJECT_DIR`" holds.
- (respec 3) common.md gives no task checkout as an exit-2 example for `remove`; the tech-lead
  batch is named `<first id>-<last id>` everywhere the manager names it: pass.
- (respec 4) init.md step 5 says the first-run scanners get no `PROJECT_DIR`: pass.
- No file outside Scope: `git diff --name-only origin/main...HEAD` lists only agents/, commands/,
  pipelines/, references/, docs/, CHANGELOG.md, and tests/acceptance/test_checkout.py: pass.
  Pre-existing tests are unchanged: pass.
- Plugin paths: every new script path is `${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh`: pass.
- `CHANGELOG.md` has an entry for the prompt rewrite: pass as the criterion is worded. It is
  incomplete for this delta's owner-visible change (blocking finding 1).
- Criteria not touched by the delta stay as reviews 1 and 2 left them (passed).

## Invariants

- Rules agree across agents: holds. The discovery input (agent, pipeline step 1, First runs, init
  step 5, names table) and the tech-lead batch name (manage.md, tech-lead.md, suite.md) agree. A grep
  for `rev-parse <lower`, `old tip`, and `tech-lead-` found no stale statement.
- Plugin paths stay portable: holds.
- Merging stays gated: holds. The delta adds no push or PR step.
- State upgrades and No owner answer is lost: not touched.

## Lint

I ran `commands.lint` in the review scratch: exit 0.

## Bot reconciliation

REPO.md has no `reviewBot` block, so no bot ran.

## Non-blocking notes

1. manage.md:740-741: the parenthetical "(not `rev-parse <lower branch>`: a `checkout.sh task`
   rerun for the upper task re-fetches the lower branch there, so its ref may already be the new
   tip)" is true as written. It does suggest that `rev-parse` would produce a wrong rebase, which it
   does not (see above). An optional, more accurate wording: "(the merge-base is the fork point
   whether or not a `checkout.sh task` rerun has already re-fetched the lower branch there)".
2. Rewrapped lines run past 100 columns: init.md:181, manage.md:443, 739, 742, 755,
   pipelines/discovery.md:31, test_checkout.py:914. This is cosmetic, and the pattern was already
   there (review 2 noted the same).
3. agents/discovery.md:70-77: the no-`PROJECT_DIR` rule comes after the `scratch` command in the
   same bullet. Putting it first ("With a `PROJECT_DIR`, ...") would read better top-down. Optional.
4. The implementer flagged pipelines/milestone.md:77-78 as out of scope: the milestone first-run
   launch does not say whether it passes `PROJECT_DIR`. It is harmless (that scanner makes no
   checkout), and I agree it is outside this ticket.

## Coverage

I read the full delta diff, the CHANGELOG entry on the whole branch, the test-file diff on the whole
branch, the CheckoutCase helpers and fixture `commit`/`git`, the manage.md names table and Batch gate,
the agents/discovery.md inputs and lint-drift bullet, pipelines/discovery.md step 1 and First runs,
commands/init.md step 5, pipelines/milestone.md stage `project`, and docs/guide.md on discovery. I
did not run acceptance (review rules); I relied on the implementer's recorded run and mutation checks.
No UI changed. LSP not used (prose and a Python test only).
REPO.md Review checklist: I applied Every diff and Engine prompts; Scripts does not apply (no script
change).
