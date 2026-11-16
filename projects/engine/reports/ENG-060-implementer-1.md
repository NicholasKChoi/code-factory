# ENG-060 implementer report 1

- Ticket: ENG-060 (Bug, prose only, risk high)
- Branch: eng-060-batch-gate-recheck-simplify-rewrite
- Tip: 01c52cd804cab07f1ddc6a3acd1c6e4d0ff7e9a7 (one commit on base)
- Base: origin/main at ba7f9db98bead3fc9bf61086077fc5a0f8678b96
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-060-batch-gate-recheck-simplify-rewrite
  (new checkout; no pre-call record or own-commit check, per common.md Checkouts skips)

## Files touched

- commands/manage.md: Batch gate step 1 records a synced origin head; step 2 states the end state; step 4 compares `ls-remote` with it before `checkout.sh task`; Recorded PR head says `headSha` is not that baseline.
- agents/tech-lead.md: step 3's sync sentence says the manager re-checks each update task and syncs again unless origin is unmoved.
- CHANGELOG.md: Unreleased entry.

`scripts/checkout.sh` and its tests are unchanged (`git diff --stat ba7f9db` lists only the three files above).

## Tests

Prose-only Bug: no unit tests, no regress scratch checkout (per instructions). `commands.unit`: 71 run, OK (18 skipped, discord.py absent). Lint (`bash -n`, `py_compile`): pass; shellcheck not run (no script changed; not installed locally). build and codegen: not set.

Mutation checks: none (no test written; prose-only).

## Prose-only Bug record

Base prose, `commands/manage.md` at ba7f9db, Batch gate step 4:

> 4. **Tech-lead**: first **re-check** each update task, bottom-up: take a fresh pre-call record
>    (as in step 1), then run `checkout.sh task "$PROJECT_DIR" <branch>` again. [...] These are human-stops (the
>    tasks stay `tested`, nothing is pushed, the cause goes under Needs you): [...] a
>    non-zero exit, reported with the script's message (a branch simplify rewrote in step 2 while
>    `origin/<branch>` stayed put stops here with exit 4, an expected guard stop whose message says this
>    call's fetch did not move origin and names a local rewrite as a cause).

Base step 2: "When the lower branch's tip moved, that rebase rewrites the upper branch's commits while `origin/<upper>` stays put, so for an update task step 4's re-check of it stops on the replay guard (exit 4)."

Changed prose, step 1 (new paragraph after the own-commit check):

> **Synced origin head**: for each task whose sync exits 0 and whose own-commit check passes or is
> skipped, record what `git -C <task checkout> rev-parse origin/<branch>` prints right after that
> check, before the next task's sync. Keep it for this Batch gate run only, like the tip the suite
> ran on; it is not written to `checkpoint.json`. Step 4's re-check compares origin's head with it.

Changed prose, step 4:

> 4. **Tech-lead**: first **re-check** each update task, bottom-up. Read origin's head with
>    `git -C <task checkout> ls-remote origin refs/heads/<branch>`. When the call exits 0 and prints
>    exactly one line, for `refs/heads/<branch>`, whose SHA equals the task's synced origin head
>    (step 1), origin has not moved since the sync: the task has no move, and no `checkout.sh task`
>    call, pre-call record, or own-commit check runs for it. Its tip stays the one the suite ran on,
>    including a rewrite simplify made in step 2. Skipping the call also skips its fetch, by design.
>    Otherwise (a different SHA, a failed call, empty output, any other output, or no synced origin
>    head recorded for the task) take a fresh pre-call record (as in step 1), then run
>    `checkout.sh task "$PROJECT_DIR" <branch>` again. [...] a
>    non-zero exit, reported with the script's message (a branch simplify rewrote in step 2 reaches
>    the call only when origin's head differed from its synced origin head or could not be read, and
>    the replay guard stops it there with exit 4).

Changed step 2: "When the lower branch's tip moved, that rebase rewrites the upper branch's commits while `origin/<upper>` stays put, so the upper branch no longer descends from `origin/<upper>`. For an update task, step 4's re-check counts that as no move while origin's head still equals the task's synced origin head (step 1), and makes no `checkout.sh task` call; when origin's head differs or cannot be read, it runs the call, which stops on the replay guard (exit 4), a human-stop."

Changed Recorded PR head: "Step 4's re-check does not compare against it: its baseline is the synced origin head (step 1), since step 1's sync pulls in an origin move without writing `headSha`."

Scenario 1 (two-task update stack, origin unchanged step 1 to step 4, simplify trims lower, rebase rewrites upper): base runs `checkout.sh task` on the upper task; `decide_reconcile` sees divergence, `guard_replay` exits 4; base prose makes that a human-stop, task stays `tested`. Changed: step 1 recorded origin/<upper> = O; step 4 `ls-remote` prints one line `O refs/heads/<upper>`; equal, so no move, no `checkout.sh task`, tech-lead launches. Same for the lower task (its synced head also equals origin).

Scenario 2 (babysitter pushes O2 to upper after step 1, simplify rewrote upper): `ls-remote` prints O2, synced head O; different, so the changed prose runs `checkout.sh task`; the guard exits 4 (rewritten branch does not descend from the held origin tip), which stays a human-stop.

Scenario 3 (owner pushed O2 before step 1, `headSha` still O1): step 1's sync fetches O2 and brings the branch onto it; synced origin head = O2. Simplify rewrites. Step 4 `ls-remote` prints O2 = synced head: no move, tech-lead launches. The prose names the synced origin head as the baseline and Recorded PR head states `headSha` is not compared, so stale O1 plays no part.

Unreadable / unrecorded: step 4 "Otherwise (a different SHA, a failed call, empty output, any other output, or no synced origin head recorded for the task)" runs `checkout.sh task`.

## Doc claims

- manage.md step 1 "Synced origin head" paragraph: the record is taken right after the own-commit check, which runs right after the sync call (manage.md step 1 "run the own-commit check right after the call, before the next task's sync"). Records for every synced task that passes, per spec-gate 2 note; a skipped check does not block it.
- manage.md step 4 `ls-remote` command: verified in this checkout: `git ls-remote origin refs/heads/main` printed `ba7f9db... refs/heads/main`, exit 0, matching `git rev-parse origin/main`; `git ls-remote origin refs/heads/no-such-branch-xyz` printed nothing, exit 0 (hence empty output is treated as unreadable). The checkout's `remote.origin.url` is `git@github.com:NicholasKChoi/code-factory.git`, the hosting remote.
- "Its tip stays the one the suite ran on, including a rewrite simplify made in step 2": no call runs, so nothing moves the branch after the suite.
- "Skipping the call also skips its fetch, by design": ticket Scope wording; the checkout's `origin/<branch>` is not refreshed.
- step 4 parenthetical "reaches the call only when origin's head differed ... or could not be read": the equal case skips the call (same step); "the replay guard stops it there with exit 4": the rewritten branch does not descend from the `origin/<branch>` the checkout holds (`scripts/checkout.sh` `guard_replay`, unchanged).
- step 2 "the upper branch no longer descends from `origin/<upper>`": rebase --onto rewrites every upper commit above the fork point onto the new lower tip.
- Recorded PR head sentence: step 1's sync writes no `headSha` (the list of `headSha` writes in Recorded PR head names tech-lead pushes, babysitter FIXED, rebase rewrites only).
- tech-lead.md "re-checks each update task before launching you, syncing it again unless origin's head still equals the head step 1's sync fetched": manage.md step 4 as changed.
- CHANGELOG entry: restates the above.

## Pinned outputs

None.

## Invariant check

- Rules agree across agents: grepped `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, README for re-check, replay guard, exit 4, local rewrite, simplify rewrote. Updated manage.md steps 2 and 4 and tech-lead.md step 3. Step 1's text naming a local rewrite as a guard stop stays true for a sync and is unchanged. manage.md "sync open-PR tasks (Batch gate steps 1 and 4)" (Checkouts section) stays true (step 4 still may call it). references/common.md exit-4 line unchanged and still true.
- Merging stays gated: no push, PR, or merge step added; tech-lead remains the only push path.
- State upgrades: no `checkpoint.json` field added (synced origin head is in-run only); no migration needed.

## Unverified assumptions added

None beyond the ticket's list (the `ls-remote` behaviors are already listed and I confirmed the missing-branch and present-branch cases above).

## Out-of-scope findings

- **Likely follow-on stop at tech-lead (important).** With this fix, scenario 1 now reaches tech-lead with the upper branch rewritten by simplify's rebase. `agents/tech-lead.md` step 3 pushes with `scripts/push.sh`, never force. The rewritten upper tip does not descend from origin's upper head, so the plain push is rejected as non-fast-forward: a human-stop after the lower branch was already pushed (tech-lead.md step 3; manage.md step 4 non-fast-forward path). So the stacked-update-with-trimmed-lower case likely still stops, one stage later, with a partial push. tech-lead.md's "a plain push suffices only because the manager syncs ..." was already untrue for this case before this change. Needs a decision (for example the rebase agent's `--force-with-lease` push for simplify-rewritten update branches, or simplify not trimming a lower branch with an update task above it). Evidence: agents/tech-lead.md lines 87-90 ("Never force-push ... A push rejected as non-fast-forward ... stops the batch"), manage.md Batch gate step 2 rebase.

## Status

needs_review
