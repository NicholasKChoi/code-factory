# ENG-078 spec gate 2

Verdict: READY

Read at origin/main. All four gate-1 gaps are closed:

- Docs: Scope now names the allow.sh header, init.md "base, always:" bullet (exists at line 167), and the three upgrade.md sentences plus the cost sentence. Each exists as described. "The other five still run" is accurate today (next, fold-knowledge, discovery, question-bot, push), so rewording without a count is right.
- Allow coverage: a criterion requires test_allow_coverage.py to pass with the call form `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.sh" "$FACTORY_DIR" <baseBranch>` and plain allow.sh to print the rule. The base rule list in allow.sh has no flag gating, so the plain run prints it.
- Output shape: stated as a property (status word plus reason category; wording free).
- manage.md: step 0.2 "Merges" exists; the ticket says the text is new and states when the script runs relative to the HEAD test. Drive reconcile refers back to `run` step 0 (Merges), so no second edit is needed.
- Guard rows for rebase, cherry-pick, and bisect are added.

Other checks: code-repo.sh accepts a state-dir clone through `code-factory.repo`, so passing `$FACTORY_DIR` works. The three tests that read the allow.sh "Always allowed:" header (test_checks_evidence, test_checkout, test_upgrade_plan) assert only specific names, so adding `pull-main` does not break them. No count or closed list in the criteria. Risk standard, Invariants none, Unverified assumptions none (tests use real git against a bare origin) and On merge format are fine. No other open ticket was found that rewrites these files.

## Notes

- The reconcile step returns early when the base tip equals `lastBaseSha`, so a `skipped` result is retried only on a later merge. The single handoff covers this; no change needed.
- Whether untracked files that git would overwrite produce a `skipped` line depends on `git pull --ff-only` failing; the implementer should map that failure to the "fetch or pull failed" or a distinct category, which the criterion already allows.
