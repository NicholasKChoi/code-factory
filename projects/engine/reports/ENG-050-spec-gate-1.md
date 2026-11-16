# ENG-050 spec gate 1

Verdict: NEEDS_SPEC

Base read: origin/main (fetched). The one open owner question (print every pass vs once) is out of this review; the ticket states a default (every pass), which is acceptable for edge behavior.

## Gaps

1. Scope / Correct as written - Scope says `cleanup:` is "the prefix `clean` already uses for owner-action lines". It does not. `cmd_clean` prints only `removed <path>` and `kept <path> (<reason>)` (checkout.sh clean_remove, judge_checkout). `cleanup:` lines belong to `convert` and migrate-state.sh. The header's `clean` output sentence also lists only removed/kept with a closed reason list. An implementer is told a precedent exists that does not. Fix: say `clean` gains a new `cleanup:` line (borrowed from `convert`'s owner-action lines), and that the header's stdout sentence for `clean` and its exit-code note are updated to describe it. Say whether the line goes to stdout (like convert's) or stderr.

2. Scope - where the check runs. `cmd_clean` returns early in two places: when `$root` is absent or a symlink, and when `walk_checkouts` finds nothing. "After its normal pass" does not say whether the stale check also runs on those paths. A code repo that has only stale admin dirs and no checkouts at all is the likeliest real case (everything already converted). Fix: the check runs on every path of `clean` that does not die, including both early returns. Add a test row for "no worktreeRoot dir" and "empty worktreeRoot".

3. Fetch option syntax - Unverified assumptions writes `git fetch -c gc.auto=0 -c maintenance.auto=false`. `-c` is a `git` option and must come before the subcommand (`git -C <repo> -c gc.auto=0 -c maintenance.auto=false fetch ...`); `git fetch -c` is not valid. The agent and command texts are meant to "state them the same way", so the ticket must give one exact form. Fix: state the exact form for scripts (`git -C "$repo" -c gc.auto=0 -c maintenance.auto=false fetch ...`) and for the agents/commands text (`git -c gc.auto=0 -c maintenance.auto=false fetch origin`), and correct the assumption line.

4. Criterion 3 cannot fail as written. `discovery.sh due` runs `fetch ... 2>/dev/null || true`, so it prints no gc error and ignores the exit code whatever the options are. Also a failing post-fetch gc still leaves `origin/<base>` updated, so "still moves `origin/<base>`" passes without the options. Fix: make the observable the gc itself, e.g. the test sets `gc.auto=1` (or `maintenance.auto=true`) in the scratch code repo with a `pre-auto-gc` hook that writes a marker file (and, to force auto gc to trigger, loose objects above `gc.auto`/`gc.autoDetach=false`); criterion: after `discovery.sh due` the marker is absent, and it is present when the call is run without the options. The "read-only worktrees dir" variant is not reliable under a test run as root; drop it or make it an alternative. Also check at the git version in use (2.43) that fetch's auto-gc actually fires the hook, since the test depends on it.

5. Criterion 4 mixes a doc-text rule with a script check. "A test over the scripts fails when `discovery.sh` loses them" is a text search over code. Per the checklist, a search over code is a gap; behavior is proven by the criterion 3 test (once fixed). The agent/command wording check is a doc-wording search and is fine. Fix: drop the discovery.sh part of criterion 4 (covered by 3), and phrase the rest as: every `git fetch` instruction in agents/, commands/, pipelines/, references/ that fetches in the code repo contains both `-c` options in the one stated form (a test greps those directories for `git fetch` lines outside checkout.sh-script contexts and checks each carries the form). Name the one known exception class: instructions that call `checkout.sh fetch` are not git fetches.

6. Criterion 2 / Scope - stale definition edge cases. The ticket treats "gitdir target no longer exists" as stale. Unspecified: an admin dir whose `gitdir` file is missing or empty (git prunes that), and a dir with a `locked` file (`git worktree prune` skips it, so the printed count would promise a prune that does nothing). Fix: state both: missing/empty `gitdir` counts as stale; a `locked` admin dir is not counted. Add rows for each.

7. Existing tests - Scope's test list is fine, but the ticket should state the rule for existing tests (pre-existing assertions stay) rather than rely on the claim "an existing test pins that clean never prunes". The pin is `test_scratch_and_clean_leave_code_repo_refs_config_and_worktrees_alone` and the legacy-worktree admin test (CleanTest-adjacent in ScratchTest); both stay valid with the new check (no stale dirs in them; a legacy worktree's gitdir target exists). No action beyond keeping the rule.

## Notes (non-blocking)

- Risk `standard` is right: no strongModelTrigger or critical path is touched by this change as read.
- Invariants: "Rules agree across agents" is the right entry; the fetch wording in `agents/ticket.md:18`, `agents/spec-gate.md:17` and `commands/manage.md:646` is the complete set found by grep (no hits in pipelines/ or references/). `scripts/migrate-state.sh:45` fetches in a migrated clone, correctly out of scope.
- The test file/class names (`CleanTest` on `ScratchBase`, `legacy_worktree` fixture helper) exist and match.
- Consider listing under Unverified assumptions that a `.git/worktrees` entry's `gitdir` file holds the absolute path of `<checkout>/.git` (what the stale check reads); fixtures can only fake it.
- CHANGELOG has `## Unreleased` at line 3; fine.

No owner gaps beyond the already-filed question.
