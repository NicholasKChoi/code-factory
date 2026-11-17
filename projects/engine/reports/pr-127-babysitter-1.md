# PR #127 babysitter tick 1

Verdict: STOPPED (PR is a draft; no checks have run for the head SHA)

- PR: #127, head `eng-078-auto-pull-main`, state OPEN, isDraft true.
- Head SHA: b987219083482cec64eedc534fcfa2421abfa818, matches the expected SHA and the remote ref (`git ls-remote`).
- `gh pr checks 127`: "no checks reported on the 'eng-078-auto-pull-main' branch".
- `gh run list --branch eng-078-auto-pull-main`: no runs at all.
- `gh api .../actions/runs?head_sha=b987219...`: total_count 0.
- Repo-wide `gh run list`: other `pull_request` runs (eng-079, eng-077) and `push` runs on main all completed successfully, so the workflow is working in general. Only this branch has no runs.
- `.github/workflows/ci.yml` triggers on `pull_request:` with no draft filter, so the draft state alone does not explain the missing run. The likely cause is that the push of this SHA did not emit a `pull_request` event (for example, it was pushed with a token that does not trigger workflows), or the run was never created for the draft. This is an inference; the Actions log does not show it.

Action taken: none. The babysitter procedure stops on a draft PR, and the only fix I can see (marking the PR ready, or pushing an empty commit to retrigger) is outside a mechanical babysit tick. No reruns were possible because there are no runs to rerun. Rerun tally unchanged at {"test": 0} (no jobs).

Escalation for the owner: decide whether PR #127 should be marked ready for review. If it is, the `ready_for_review` event should start ci.yml. If checks still do not appear, push a new commit or close and reopen the PR to fire a `pull_request` event for SHA b987219083482cec64eedc534fcfa2421abfa818.

Classification: infra or workflow-trigger question, not a code defect. Nothing in the diff was examined.
