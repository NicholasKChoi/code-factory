# ENG-055 implementer 2

Status: needs_review
Branch: eng-055-open-pr-pass-skip-checks-without-max-merge-risk, tip 810dd3390640a1eb1d8d774910d5d9392ec1d2d2 (base main f774eaf)
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-055-open-pr-pass-skip-checks-without-max-merge-risk

## Files
- commands/manage.md: gate paragraph in Open-PR pass; step 3 labelled "(`maxMergeRisk` set)"; stage-table-adjacent sentence "reconciled by the open-PR pass (and auto-merged when `autoMerge.maxMergeRisk` is set)"; Auto-merge caller list qualified.
- pipelines/retro.md: retro sentence qualified.
- CHANGELOG.md: Unreleased bullet.

## Prose-only bug record
Base (commands/manage.md at f774eaf, Open-PR pass): "With no candidate, the pass is intake, then the end on **milestone close**. With one or more, in order, ... 1. Reconcile ... 3. Auto-merge each other candidate still open, under the unchanged Auto-merge conditions ..." with no mention of maxMergeRisk, so an empty value still reaches step 3 and runs checks-evidence.sh, then step 5 logs needs-you.

Changed: "With `REPO.md` `autoMerge.maxMergeRisk` empty, nothing could qualify under Auto-merge, so the pass runs only steps 1, 6, and 7. It skips steps 2 to 5: no `checks-evidence.sh` or `ci-wait.sh` call, and no `needs-you: #<n> not auto-merged` line or handoff item."
Step 7 still ends on milestone close. With maxMergeRisk set, steps 2-5 are untouched.

## Other statements checked
- manage.md ~177/182 (drive end text, reconcile-first): about reconcile only; true as is.
- Stage table `retro` row: "the open-PR pass (below)"; no claim of merging; unchanged.
- Auto-merge caller list and the "reconciled and auto-merged" sentence: fixed (see above).
- pipelines/retro.md: fixed.

## Checks
- Lint: bash -n over scripts and migrations passed (shellcheck not run separately; no scripts changed). py_compile not rerun; no code changed.
- Unit: 71 tests OK (18 skipped, discord.py absent).
- No tests or mutation checks: prose only.
- Acceptance not run (not a harness change).
- Invariants: gating strengthened, no merge condition changed. Rules agree across the files grepped.

Unverified assumptions added: none. Out-of-scope findings: none.
