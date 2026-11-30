# ENG-198 implementer-13 (Re-spec 4 pass)

Branch eng-198-standalone-behind-conflict-resolve, tip 53cb715be44e24aef7971dbf59aaee70ae688001, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-198-standalone-behind-conflict-resolve. Base origin/main 587b5b3. No origin/<branch> existed, so no own-commit check applied.

## Files touched (on top of 949e5ad)
- commands/manage.md: Rework step 2 (base-behind route only sets status, launches at gate step); Lean picks and Rows (rebase-agent launch for any row on sonnet/haiku, deferred on opus with a `deferred` behind line, non-low `rework` waits); run step 0.5 `behind:` format and dedupe; Mode merge step 1 and step 3; Open-PR pass step 1; Rebases base-behind caller (merge-form check via `rev-list --merges`, fork form otherwise), exit 3 and merge-form launch, Pushed, Aborted (append `(rebase)` Rework, set `rework`, no launch in reconcile), Failed, and the `behind:` line definition.
- agents/rebase.md: description; base-behind merge input case; new "Base-behind merge" section (merge, abort, ancestor check, plain `push.sh`); merge-commit PR reported failed in the conflict case; Report back (pushed, aborted, failed).
- docs/guide.md: PR row (merge keeps a merge-holding branch current), agents-table `rebase` row.
- README.md: elided-agents sentence.
- agents/implementer.md, agents/docs.md: unchanged in this pass (949e5ad text stands).

## Tests
`python3 -m unittest discover -s tests/acceptance -p test_rebase.py`: 24 pass, no assertion edited. Lint (bash -n, py_compile) ok. No build, codegen, or unit changes; no test files added.

## Prose-only Bug evidence (base 587b5b3 vs changed)
- Scenarios A/B/C: base manage.md Rebases: "1, 3, 4, or any other exit: put the script's output under Needs you ... A conflict (3) stays with the owner." Changed: "3 (conflict, nothing pushed), and the merge form: launch `code-factory:rebase` ..." with Pushed/Aborted/Failed outcomes.
- Scenario E: base had no merge check; the fork-form call replays linearly. Changed: "Merge form, when the history holds a merge commit: make no `rebase.sh` call".
- Scenario F dedupe: base step 0.5: "a PR whose latest `behind:` line ... has a non-zero exit at the current base tip is not called again". Changed: only result `failed` blocks; `deferred`, `aborted`, `pushed` never do.

## Mutation checks
`mutation-items.sh` at 53cb715 prints `at 53cb715be44e24aef7971dbf59aaee70ae688001 e3b0c44298fc1c14` and no items: no test was added or changed, so there are no rows and no scratch was created.

## Doc claims
Each sentence added in manage.md, rebase.md, guide.md, and README.md describes the prose steps in those same files. `rev-list --merges origin/<baseBranch>..<branch>` prints one SHA per merge commit in that range.

## Invariant check
Merging stays gated: the rebase agent's merge pushes a branch only and opens or merges no PR. Rules agree across agents: the grep for "stays with the owner" and "launches no agent" finds no stale base-behind statement. Plugin paths portable: only `${CLAUDE_PLUGIN_ROOT}` is used.

## Unverified assumptions
Ticket field already lists the GitHub rebase-merge assumption. Nothing added.

## Out-of-scope findings
none

## Verdict
verdict: needs_review
tip: 53cb715be44e24aef7971dbf59aaee70ae688001
