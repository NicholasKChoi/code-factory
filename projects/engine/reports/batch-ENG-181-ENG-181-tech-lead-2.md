# Tech-lead: batch ENG-181-ENG-181

## Decision

No blockers and no untested hotspots. Pushed and opened the draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/253 - base `main` - new - head 534ed38228cdea411540c3a8d1f103e9a8e00a0c

## Merge risk
**high** - a revert does not undo it: migration 013 rewrites each state dir's REPO.md and the template moves `stateVersion` to 13; it also changes the gate that decides whether a PR auto-merges.

## Review focus
- [`scripts/ci-wait.sh:101-143`](https://github.com/NicholasKChoi/code-factory/pull/253/files#diff-67634e3d4fbba42d8f7bdfa9a03408b23c2e99426e289eed7805be57cbd2e50eR101-R143) - if a single passing entry satisfied a name, or a match were by substring, a head with a failed or missing `ci` run would qualify and auto-merge - check the per-name bucket rule and the whole-name match on `name` or `workflow` - pinned by [`tests/acceptance/test_ci_wait.py`: test_buckets_and_matching](https://github.com/NicholasKChoi/code-factory/pull/253/files#diff-d0c9d0484c886641a3aaafd89a83d8a185628bcbff9ac7b32fc7bd935e3ac912R79-R108)
- [`scripts/required-checks.sh:55-96`](https://github.com/NicholasKChoi/code-factory/pull/253/files#diff-a476d0519a8b6739e675cedc115a398ff471723d6f9f5970c932c7b42f932fbeR55-R96) - a value the owner meant as a list but the parser read as empty would silently drop the guard and restore the unguarded merge - check that every unrecognized form reaches `fail()` - pinned by [`tests/acceptance/test_required_checks.py`: test_malformed_values_exit_the_config_code](https://github.com/NicholasKChoi/code-factory/pull/253/files#diff-c58df3b4571dde0ff8f3374814265ea6e8151c62b74f945aa23e94d1896bdadfR60-R84)
- [`migrations/013-required-checks.sh:34-62`](https://github.com/NicholasKChoi/code-factory/pull/253/files#diff-a70ab1acfd55d5a9b5868340d54fd815b53c6d5302c55f8751ac08f92d1e1433R34-R62) - a wrong insertion point would put the line outside the `autoMerge` block or between `requireChecks` and its comment lines, corrupting every user's REPO.md on upgrade - check the block bounds and the continuation-comment skip - pinned by [`tests/acceptance/test_required_checks_migration.py`: test_adds_the_template_line_once_at_each_anchor](https://github.com/NicholasKChoi/code-factory/pull/253/files#diff-dc308ec7dcda9a5e6e997ff0a1f96663547a3eeeada431c9a6b3df050b70e325R56-R75)

## Reviewed

- Range: 8c7cd80 (merge-base with origin/main)...534ed38, 7 commits.
- Files: 16 changed; +947/-43 in total, +417/-39 reviewable without the acceptance tests (scripts/ci-wait.sh, scripts/required-checks.sh, scripts/checks-evidence.sh, scripts/run-pass.py, migrations/013-required-checks.sh, templates/REPO.md, commands/manage.md, commands/init.md, docs/guide.md).
- Invariants checked. Merging stays gated: the change only tightens the qualify condition, and it adds no gh pr create, ready, or merge call. State upgrades are never skipped: migration 013 is the next number above main's highest (012), and the template stateVersion is 13. Rules agree across agents: the only callers of ci-wait.sh and checks-evidence.sh are commands/manage.md and scripts/run-pass.py, and both were updated; agents/ has no caller. Plugin paths stay portable: the new manage.md call uses `${CLAUDE_PLUGIN_ROOT}`. No open questions in PROJECT.md. No criticalPaths symbol touched.
- Stack check: one standalone task on `main`, so the stack is trivially linear. No PR existed before this run.

## Non-blocking notes

- A `skipping` bucket fails a required name, as the ticket specifies. If an owner lists a workflow name whose workflow has a conditionally skipped job (`if:`), every head fails the check, and the PR never auto-merges. GitHub branch protection counts a skipped required check as passing. The init.md offer to fill `requiredChecks` from workflow names makes this easy to hit. A follow-up could match job names only, or treat `skipping` as passing. This is not a correctness blocker: the behavior is spec'd and it fails closed.
- Upgrade transition: a manager session whose loaded manage.md predates the merge calls `ci-wait.sh <repo> <pr> <interval>` without `--factory`. That call gets usage exit 2, which falls into the babysitter branch for that pass. It fails closed and stops once the session reloads.
- checks-evidence.sh now buffers ci-wait.sh's stderr and prints it after the call returns, where it used to stream it. This only matters to someone watching live.
- The migration inserts the field with `\n` line endings even in a CRLF REPO.md. This is cosmetic.

## Verdict
verdict: OPENED
pr: ENG-181 253 534ed38228cdea411540c3a8d1f103e9a8e00a0c new
