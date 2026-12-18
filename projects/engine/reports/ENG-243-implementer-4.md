# ENG-243 implementer report 4

- Ticket ENG-243, branch eng-243-babysitter-stop-wording, tip 1a4775e6821fbd7ee2fcd04c50423bc105607447
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-243-babysitter-stop-wording
- Base: main at 17e2380b17b25d7167fcf24ac445afc6a99e2da4. The checkout was created fresh, so the own-commit check is skipped.

## Files touched

- `commands/manage.md`: Mode `babysit`. The "No verdict word" bullet now requires one of the three step-1 stops. A new bullet routes any other verdict-less report as a missing report.
- `agents/babysitter.md`: the `description` names the step-1 stop report as a fifth output with no verdict word. Report back says the same.

## Tests

- `test_load_budget.py`: 4 tests, OK.
- `test_allow_coverage.py`: 19 tests, OK.
- No unit or acceptance test was added, because the change is prose only and CLAUDE.md forbids wording tests. `mutation-items.sh` was not run (see Mutation checks).

## Doc claims

- Quoting `commands/manage.md` Mode `babysit`: "No verdict word, and the text reports one of the babysitter's three step-1 stops (PR not `OPEN`, no longer a draft, head SHA changed; match the case, not the exact wording)". This is true against `agents/babysitter.md` Tick step 1 lines 24-26, which are unchanged.
- Quoting the new bullet: "No verdict word and none of those three stops ... rerun the babysitter once with the same inputs and log an `issue:`; when the rerun is also malformed, stop that step and put it under Needs you." This is true against the Rules missing-output paragraph (`commands/manage.md` around line 2303), which reruns once and logs an `issue:`.
- Quoting the `agents/babysitter.md` description: "or, when its step-1 check finds the PR not open, no longer a draft, or moved to another head, a stop report with no verdict word". This is true against Tick step 1.

## Bug evidence (prose-only)

- Base prose, `commands/manage.md` at 17e2380 (Mode `babysit`): "No verdict word (the babysitter's step-1 stop: PR not `OPEN`, no longer a draft, or head moved): ends babysitting of that PR for this pass ... add no handoff item and no `issue:`".
  - It keys on the absence of a verdict word alone. A garbled or truncated report therefore ends babysitting quietly.
- Changed prose: the quiet bullet needs one of the three stop cases. "No verdict word and none of those three stops (garbled, truncated, or unrelated text): a malformed report, not a quiet end."
  - That bullet then applies the one rerun, the `issue:`, and Needs you.
- Real stop: "PR is no longer a draft, not babysitting" still matches the quiet bullet, which keeps the same no-GREEN, no-handoff, no-`issue:` handling as the base.

## Mutation checks

Not applicable: no tests were added or changed, so `mutation-items.sh` lists no items and no `mutate-<id>` scratch was created. Not run; the self-check is the only check I ran on the report.

## Results

- Codegen, build, and `unit`: not run. `codegen` and `build` are unset in REPO.md, and `unit` covers only `bot/tests`, which this diff does not touch.
- Lint: not run in full. Only the load-budget and allow-coverage parts of `commands.lint` ran (both pass); the script syntax, py_compile, shellcheck, and migration-check parts did not, because no script changed.
- Size: `commands/manage.md` is under `MANAGE_LIMIT`, as `test_load_budget.py` passes.
- Invariants: Rules agree across agents (checked against babysitter Tick step 1 and the Rules missing-output paragraph). Merging stays gated (no merge path changed). Plugin paths stay portable (no path added).
- No Unverified assumptions were added.
- No defects were found outside the diff.

## Verdict

verdict: needs_review
tip: 1a4775e6821fbd7ee2fcd04c50423bc105607447
