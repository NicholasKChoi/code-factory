# ENG-249 implementer report 7 (Rework 1)

Branch eng-249-manage-drive-next-checkouts-pointers, tip 67e8e892c8ac060564e7fb2446e320dfc2ac9b9b, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-249-manage-drive-next-checkouts-pointers. Base 2489f11.

The checkout existed with tip a8f79f5 and was unchanged by `checkout.sh task`, so the own-commit check was skipped under the unchanged-tip rule.

## Files
- commands/manage.md: the three Required fixes, plus offsetting cuts.

## Fixes (all ticked in the ticket)
1. Mode `run` step 1 now reads: "the spec check (Gate order) on `draft` and re-specced `needs_spec` tasks (latest `ticket` report newer than its latest `spec-gate` report, Files)."
2. Mode `drive` intro: "`drive-loop.sh` runs each pass that way except a pass-driver `run` pass (Fresh-session loop)." `drive once` runs a single pass and returns, and the Fresh-session loop citation, are kept.
3. Fresh-session loop: "instead runs each pass as a new headless `drive once` session, except under the pass driver below." The `--lean` / Lean clause is kept.

## Offsetting cuts (inside the owned sections)
- Pass driver paragraph: "it walks the fast path of the gates and hands everything else to `reports/driver-handoff.md`" became "(its header is the contract)". Held by the `scripts/run-pass.py` docstring (fast path, driver-handoff.md).
- Handoffs, terminal phase design item: cut "(reachable from a phone through Remote Control, docs/guide.md)". `docs/guide.md` (Remote Control, around line 619) holds it.
- Handoffs, same item: cut ", whose polls are answered in that session,". The item still names the milestone's design conversation as what waits on it.

## Bytes
Base 2489f11: 178,617 B. Before this rework (a8f79f5): 170,614 B. After: 170,584 B. That is 8,033 B under the base, and the 8,000 B target is 170,617 B.

## Tests
- `test_load_budget.py`: OK.
- `test_allow_coverage.py`: OK.
- I did not run the full acceptance suite. The diff is prose only in `commands/manage.md`.
- No test was added or changed, so there are no mutation items. `git diff --stat` for this pass shows `commands/manage.md` only.
- Codegen, build, and lint do not apply to this prose-only change. Unit tests do not cover `commands/`.

## Invariant check
Rules agree across agents: the re-specced definition now matches the Files rule it cites. Merging stays gated and plugin paths stay portable: nothing there changed.

## Verdict
verdict: needs_review
tip: 67e8e892c8ac060564e7fb2446e320dfc2ac9b9b
