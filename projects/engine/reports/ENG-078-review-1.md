# ENG-078 review 1

Branch eng-078-auto-pull-main, tip 787f2aafb0c528a779d75378c93637e01c410715, base origin/main. Full review.
Type: Chore. Risk: standard.

**Verdict: REQUEST CHANGES**

## Blocking findings

1. `scripts/pull-main.sh:36` and `scripts/pull-main.sh:42` - checklist(Scripts) - two guards fail open.
   Both test the output of a command substitution inside `[[ ]]`, so the guard ignores the command's exit
   status. If `g status --porcelain --untracked-files=no` fails, `[[ -z "" ]]` holds and the tracked-changes
   guard passes. If `g rev-parse --git-path <marker>` fails, `[[ -e "" ]]` is false and the operation guard
   passes. I confirmed the shell behavior: `set -euo pipefail; [[ -z $(false) ]]` is true and the shell
   does not exit. This matters because `git merge --ff-only` still fast-forwards over staged or unstaged
   changes in files the incoming commits do not touch. The status guard is therefore the only thing that
   keeps a dirty tree from being pulled. This is the "empty-output test standing in for an exit status"
   that the REPO.md Scripts checklist and the LESSONS.md fail-closed entry forbid.
   - Direction: assign each value with a plain assignment so `set -e` stops the script when git fails,
     then test the variable:
     - line 36: `p=$(g rev-parse --path-format=absolute --git-path "$marker")` followed by
       `[[ ! -e $p ]] || skip "operation in progress ($marker)"`;
     - line 42: `changes=$(g status --porcelain --untracked-files=no)` followed by
       `[[ -z $changes ]] || skip "tracked changes"`.
   - Update the header's exit-status line to match, for example: "0 for every line above; 2 for bad
     arguments or a path with no resolvable checkout; any other non-zero status when a git command a
     guard depends on fails".
   - Every other decider fails closed:
     - symbolic-ref (line 39) skips on failure;
     - fetch (line 44) skips on failure;
     - `rev-parse` (lines 47-48) are plain assignments under `set -e`;
     - `merge-base` returning 128 (lines 49 and 53) ends in the line-53 skip.

2. `scripts/pull-main.sh:44` - convention - the fetch omits `--no-auto-maintenance`. Every `git fetch`
   the factory runs in the code repo passes that flag. See `scripts/discovery.sh:18`, `commands/manage.md:794`,
   and CHANGELOG.md:161-166: stale `.git/worktrees` admin dirs "make every `git fetch` report an
   auto-maintenance error in a read-only sandbox". In that environment, this fetch's failure is caught
   by `|| skip "fetch failed"`, so every headless reconcile would skip and file a handoff. The
   auto-pull would never run in exactly the sandboxed drive pass it exists for.
   - Direction: `timeout --kill-after=5 60 git -C "$repo" fetch --no-auto-maintenance -q origin "+refs/heads/$base:refs/remotes/origin/$base"`.

3. `commands/manage.md:801-807` - checklist(Engine prompts) (text) - the new step does not say what
   reconcile does when the `pull-main.sh` call is denied or exits non-zero (exit 2, or the git
   failures from finding 1).
   - Every other script call in manage.md states this (manage.md:26-36, 57, 61, 84, 1294-1296). The
     LESSONS.md script-contract entry requires it for a new prompt call.
   - The denied case is live, not hypothetical. Until the owner reruns `allow.sh`, a headless pass has
     no `pull-main.sh` rule. The step as written then files no handoff, so the owner loses the pull
     notice the old Conventions test gave.
   - Direction: append this sentence after "...which quotes the skip reason and asks the owner to pull.",
     verbatim: "A denied call or a nonzero exit is handled like `skipped`: the handoff names plain
     `allow.sh` for a denied call (the rule is in its base group) or quotes the script's message."
   - Checked against the code: plain `allow.sh` prints `Bash(bash $scripts/pull-main.sh *)`
     (scripts/allow.sh:55, base `rules` array, no flag). The sentence adds facts and removes none.

## Spec gaps

None that block. See note 3 on mid-pass script/prompt version skew; the ticket's Out of scope covers it.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Clean, behind: `pulled` with old and new tip, HEAD equals origin | pass | pull-main.sh:47-56. `test_fast_forwards_a_clean_checkout_behind_origin` asserts the status word, both 12-char tips, HEAD, and zero merges. |
| 2 | Already current: `current`, nothing changes | pass | pull-main.sh:49-51. `test_current_changes_nothing` compares the full snapshot. |
| 3 | Nine skip rows: `skipped` plus category, exit 0, byte-identical | pass (by reading) | `PullMainSkipTest.CASES` has 9 rows. `check_skip` snapshots after setup and asserts the status word, the reason, exit 0, and an unchanged HEAD, status, `diff HEAD`, refs/heads, and README. I traced each row with its guard removed: it would print `pulled`, print a different reason, or exit 1, so each row fails. Merge, rebase, and cherry-pick rows use hand-made markers; that isolates the guard, as the implementer explains. |
| 4 | Untracked files do not block; an untracked file that would be overwritten skips and is kept | pass | `test_untracked_files_do_not_block` and `test_an_untracked_file_the_commit_would_overwrite_skips_and_survives` |
| 5 | No merge commit; no other branch changed | pass | `merge --ff-only` only (line 55). The test asserts `--merges` count 0. The other-branch row snapshots `refs/heads`. |
| 6 | State dir as path acts on the code repo | pass | `PullMainStateDirTest` with the fixture's in-repo state clone (`code-factory.repo` set by init-state.sh). Without code-repo.sh resolution the code HEAD assertion fails. |
| 7 | manage.md step 0.2 text | pass, with finding 3 | manage.md:801-807 states the convention condition, the plugin-directory trigger, `current` and `pulled` filing no handoff unless `bot/` changed, and `skipped` filing or extending the single handoff with the reason. |
| 8 | allow coverage: manage.md call form; plain allow.sh prints the rule | pass (by reading) | The call is `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.sh" ...` with no prefix. allow.sh:55 adds the rule. `test_base_rules_cover_...` gains the call. I did not run the acceptance tests (review runs none). |
| 9 | allow.sh header, init.md, and upgrade.md name pull-main; no count of lookups; pre-existing tests keep their assertions | pass | allow.sh:8, init.md:168, upgrade.md:31, 36, 39, 49. "the other five" is now "the other lookups". The one pre-existing assertion changed is `len(calls)` 6 -> 7 in the base-rules test, a count of that test's own setup input. The ticket allows extending that test and keeps "its other assertions". |
| 10 | bash -n and shellcheck -S warning; commands.acceptance | bash -n and shellcheck: pass. acceptance: unverified | I ran `commands.lint` (exit 0, shellcheck present at /usr/bin/shellcheck). The acceptance run is not mine to do; the implementer reports 356 OK. |
| 11 | No INVARIANTS.md regressions | pass | See below. |

Chore check:
- No pre-existing assertion was changed outside the ticket's rule.
- The owner-visible change (an automatic pull in place of a handoff) is the ticket's own scoped decision.

## Invariants touched

- **Rules agree across agents** (commands/**): holds.
  - No other prompt states the pull handoff. A grep for `pull --ff-only`, "main checkout", and
    "pull main" finds no conflicting statement.
  - The allow-rule lists in allow.sh, init.md, and upgrade.md agree.
  - common.md:79 ("Never `cd` into or write to the main checkout") addresses agents in checkouts, not
    the manager's reconcile (note 2).
- **Merging stays gated** (scripts/**, commands/manage.md): holds. No `gh pr` call is added.
- **Plugin paths stay portable**: holds. The call uses `${CLAUDE_PLUGIN_ROOT}`.
- **State upgrades are never skipped**: not touched. There is no REPO.md field or format change, so no
  migration is needed. The On merge item edits Conventions prose only.

## spec-checklist

Every item that applies holds:
- Key surfaces are untouched.
- Nothing listed as out of scope is implemented.
- No invented constant answers an open question. The 60 s fetch timeout is a script detail, not an open
  question.
- Names state intent.
- The rules agree, with finding 3 pending.
- No new gh pr calls.
- Paths use `${CLAUDE_PLUGIN_ROOT}`.

## REPO.md Review checklist

- Every diff:
  - no REPO.md field change, so no migration needed;
  - `${CLAUDE_PLUGIN_ROOT}` used;
  - rule consistency checked;
  - CHANGELOG entry present and accurate against the whole diff.
- Engine prompts:
  - The step runs in the manager's reconcile and reads `$FACTORY_DIR`, which manage.md already passes
    to other script calls (lines 23, 50, 135).
  - The denied and nonzero handling is missing (finding 3).
- Scripts:
  - The usage header matches the parsing.
  - Every git command runs in `$repo`, resolved through code-repo.sh and checked with `rev-parse
    --git-dir` before any use.
  - No systemd dependency.
  - No staging.
  - The destructive step (the merge that moves files) has two fail-open deciders (finding 1).
- Bot, Hook: not touched.

## Lint

`commands.lint`: clean. `shellcheck -S style` raises only SC2015 (info) at pull-main.sh:29. The
`A && B || C` there behaves as intended (it errors when B fails), and info is below the repo's
`-S warning` bar.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

1. `tests/acceptance/test_pull_main.py:165-167` builds the skip table by `setattr`-generating one method
   per row. The repo's table style is a `subTest` loop over a case list (exemplar
   `tests/acceptance/test_lock.py:158`, `test_checks_evidence.py:97`). Per-row isolation is a real need,
   and a `subTest` loop that builds a fresh `Scratch(False)` per row and cleans it up would keep the house
   style.
2. common.md:79 tells agents never to write the main checkout, and the manager's reconcile now does,
   through pull-main.sh. A reader may want common.md or manage.md to name this as the one sanctioned
   writer. Not a contradiction as written: that rule is under agent Checkouts.
3. The pull runs mid-pass. Scripts the same manager pass calls afterwards come from the new tree, while
   its loaded prompts are the old ones. A merged change to a script's arguments or output could misfire
   for the rest of that pass. The ticket marks reloading prompts out of scope, so this is for the owner
   to weigh, not a finding.
4. pull-main.sh:55 discards git's stderr. For a `pull failed` skip, the handoff cannot name the
   untracked file that blocked the pull. Including git's first error line in the reason would save the
   owner a lookup.
5. `git merge` (line 55) still runs auto-maintenance. Its exit status is ignored, so this is harmless,
   but `-c maintenance.auto=false` would match the factory's stance on the code repo.
6. commands/upgrade.md:31, 39, 49 now run well past the paragraph's ~100-column wrap. Rewrap.
7. The implementer report says "no pre-existing assertions edited". The `len(calls)` count in the
   base-rules test did change (6 -> 7). The ticket's rule covers it, but the claim is inaccurate.
8. Untested: a sandboxed drive pass that cannot write a tracked file during the merge would leave a
   partial tree. Tracked dotfiles here are `.gitignore`, `.gitattributes`, `.github/`, and
   `.claude-plugin/`. None is on the sandbox's /dev/null mount list as I know it.

## Coverage

- Files reviewed in full:
  - scripts/pull-main.sh
  - scripts/allow.sh (diff and rules array)
  - commands/manage.md (step 0 and the denied-call conventions)
  - commands/init.md (diff)
  - commands/upgrade.md (Permissions check)
  - tests/acceptance/test_pull_main.py
  - tests/acceptance/test_allow_coverage.py (diff)
  - CHANGELOG.md (entry)
  - Compared against: scripts/code-repo.sh, scripts/push.sh, tests/acceptance/fixture.py, and
    tests/acceptance/test_lock.py.
- Not run, per role: the acceptance suite.
- No LSP was available.
