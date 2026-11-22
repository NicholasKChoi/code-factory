# ENG-123 spec-gate (report 2)

**Verdict: NEEDS_SPEC**

ticket-lint printed no errors or warnings. Read at origin/main; no scratch checkout made.

## Gaps

1. Risk - `Risk: standard` is understated - the script force-pushes in an order a result depends on (check PR bases before any push, parents before children, verify before push, stop above a conflict), which is a PROJECT.md `strongModelTriggers` item ("concurrency, or the order of operations a result depends on"). The ticket also changes the manager-to-agent launch contract in `commands/manage.md` Rebases, which callers depend on. - Proposed fix: set `Risk: high`. Item 16 then applies (gaps 2 and 3).

2. Untested hotspots (high risk) - the criteria miss these failures, each needing a test that fails when the logic breaks:
   - A failed verify (new parent tip not an ancestor, or extra or missing commits above it) must push nothing for that child or any above it. Criterion 4 only says the failure is "reported with its cause". Add: a test that forces a verify failure and asserts origin is unchanged for that child and above, and the exit is the other-failure code.
   - The failed-push path (non-lease rejection) must stop the cascade and name the branches left unprocessed. Add a test asserting no child above the failed push moves.
   - The replay base selection from `git cherry` (a child whose own commits are interleaved with commits already on the new parent, or a child with no `+` lines) is the logic that decides which commits get dropped or duplicated. Criterion 1 covers only the plain case. Add a case with a cherry-equivalent commit already on the new parent, and state what happens when there are no `+` lines.
   - The scratch checkout is removed on every exit, including the base-mismatch and other-failure exits. Criterion 2 asserts it for the conflict exit only. Make it a table over all exits.
   - The lease test (criterion 5): the script fetches inside its own scratch checkout, so a test cannot move origin "since the script fetched" unless it hooks a point after the fetch. Scope must say where the `gh pr list` call sits relative to the scratch checkout (after it), so a `gh` stub can move the child on origin during that call. Otherwise the criterion cannot be exercised.

3. Grounded scope / ambiguity (the main path) - the script's inputs and expected parent are undefined for the Auto-merge path. Auto-merge calls Rebases after a bottom PR merges. By then GitHub has usually re-pointed the next PR's base to the base branch (or it still names the merged branch). The ticket does not say what "moved branch" and "expected parent" are then, so the common case may always hit the base-mismatch exit and launch the agent, which defeats the ticket. An implementer would guess. - Proposed fix: state the expected-base rule for each caller (tech-lead update push, babysitter FIXED, Auto-merge after a merge) and whether a PR based on the base branch counts as a match for the lowest child.

4. Grounded scope - how the script gets `host`, `repo`, and `prAuthor` for `gh pr list` is not stated (the agent today uses `--search "is:open is:pr author:<prAuthor>"` with `--limit 100` and `REPO.md`). Also unstated: what happens when a listed branch has no open PR. - Proposed fix: say the script reads those fields from `$FACTORY_DIR/REPO.md` (via the project dir argument) and use the agent's query, and say a branch with no open PR is a base-mismatch exit (or other-failure).

5. Docs - `agents/tech-lead.md` line 100 says "the rebase agent is the only agent that force-pushes (`--force-with-lease`)", which becomes false once `rebase.sh` force-pushes. Line 116 ("After a rebase cascade ... moves `origin/<branch>`") and `commands/manage.md` ~line 1120 also describe the cascade as an agent action, and the sync reasoning is unaffected but the wording should not name only the agent. `agents/tech-lead.md` is not in Scope. Also check `agents/babysitter.md` for the same claim. - Proposed fix: add `agents/tech-lead.md` to Scope (reword to "the rebase step (`rebase.sh` or the rebase agent) is the only one that force-pushes"), and make the cross-reference criterion cover it.

6. Contracts - exit codes are required to be "three distinct codes the header documents", but `commands/manage.md` and the tests must act on them. Fine to let the implementer pick the numbers, but the ticket should say the manager's prose and the header use the same numbers, and which code means success (0), so the tests and manage.md agree. - Proposed fix: pin: 0 success, and name the other three by outcome in Scope; require manage.md to cite the header's numbers.

## Notes

- Criterion 7 is checked by reading, which is acceptable here because it is doc wording; the added tech-lead.md fix falls under it.
- Unverified assumptions lists only the `gh pr list` field shape. Fine for the stubbed `gh`; the real git behavior is exercised against the fixture's bare origin.
- The `test_allow_coverage.py` rule scan reads every `${CLAUDE_PLUGIN_ROOT}/scripts/` call in the prompt files against `allow.sh` with all flags, so the new manage.md call passes once the `--with-prs` rule exists. `test_base_rules_cover_the_prompt_scripts_and_push_needs_with_prs` pins the `push.sh` split; add a parallel `rebase.sh` row rather than a hand list.
- A denied `rebase.sh` (repo without `--with-prs`) means the agent would be denied `push.sh` too; the ticket's "handled like `push.sh` denied" is sufficient.
