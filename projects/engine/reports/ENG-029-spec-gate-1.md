# ENG-029 spec gate 1

Verdict: READY

Checked at origin/main.

- Scope is grounded. `agents/suite.md` step 4 reads "teeing output to a log" with no location, as the ticket quotes. Step 1 names the scratch checkout `suite-<batch>`, so the batch-named log is a natural fit.
- A grep of `agents/`, `commands/`, `pipelines/` and `references/` finds no other statement of where the suite log lives. `commands/manage.md` mentions only the suite gate, never a log path. The "fix any that disagree" scope will most likely be a no-op.
- The criteria are observable by reading the doc. Criterion 3 is a search criterion over prompt wording, which is allowed. No tests reference `suite.md`.
- Risk is low and the work is prompt text only. Invariants is "Rules agree across agents", whose Paths match `agents/**`. No contract, schema or diagram applies. On merge is `none`.
- No open questions.

## Notes (non-blocking)

- Unverified assumptions is `none`, but the change relies on spawned subagents having a scratchpad directory in their environment. `common.md` and `agents/research.md` already assume this. Optionally state a fallback, for example a file in the parent of the checkout that is not under `worktreeRoot`, or just report the log path if no scratchpad exists.
- The suite runs on haiku. Wording should be a concrete path form such as `<scratchpad>/suite-<batch>.unit.log` so each run produces the same shape.
- Source says "GitHub #47". The unreleased changelog introduces the `GitHub issue #<n>` form in `Source` so tech-lead can write `Fixes #47`. Use that form if the PR should close the issue.
