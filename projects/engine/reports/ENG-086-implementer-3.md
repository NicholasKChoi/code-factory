# ENG-086 implementer report

- Branch eng-086-stale-body-path-by-script, tip 3b22d63d14efe21e97ed83e6ea87b99b6d5d1862
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-086-stale-body-path-by-script
- Status: needs_review

## Files
- agents/tech-lead.md: failed-PATCH save takes its path from `next.sh ... report pr-<PR number> stale-body`; non-zero exit or no path means no file and the failed PATCH is reported with the exit.
- tests/acceptance/test_manage_next_calls.py: TECH_LEAD_REQUIRED table, two tests (required text present and no "next free number"; moved-to-another-section is missing).
- CHANGELOG.md: Unreleased entry.

No change to commands/manage.md or docs: grep of `stale-body` found no statement of `<k>` as per-PR from 1 or chosen by tech-lead. manage.md "keep the highest `<k>`" stays true under the shared counter.

## Tests
- test_manage_next_calls.py: 5 pass. Full acceptance: 379 pass.
- Lint: the REPO.md lint command was not run whole (my extraction of it failed); ran `python3 -m py_compile` on the changed test file, which passed. No shell script changed. Build/codegen unset. `commands.unit` not run (bot tests; no bot change).

## Doc claims
- agents/tech-lead.md step 3: "the path `bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" report pr-<PR number> stale-body` prints, ... with `<k>` the shared report counter" and "When that call exits non-zero or prints no path, write no file and report the failed PATCH with the call's exit." Backed by scripts/next.sh report (counter per id, `<id>-<agent>-<n>.md`).
- CHANGELOG entry restates this.

## Bug regression (prose plus test)
Base (origin/main agents/tech-lead.md) has "`<k>` the next free number (never overwrite ...". Ran the new tests against base prose (base file swapped in, then restored): 3 failures, including "stale-body path comes from the report counter call" missing and `'next free number' unexpectedly found`. Pass after the change.

## Mutation checks (all undone with git checkout, tree clean)
- Call text changed to `... other` (tech-lead.md): required-call row fails in both tests.
- Failure sentence replaced by "guess a name": failure-sentence row fails in both tests.
- "shared report counter" changed to "next free number": the NotIn assertion fails (the table rows still pass, as expected).
- Moved-text break: each row's test reports exactly its own `why` when its text moves to another section (passes on clean tree).

## Invariants
Rules agree across agents: manage.md Stale PR body and tech-lead.md now describe one file name form (`pr-<n>-stale-body-<k>.md`); glob readers unaffected.

## Unverified assumptions added
None.

## Out-of-scope findings
None.
