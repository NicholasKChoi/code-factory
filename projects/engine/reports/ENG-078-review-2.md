# ENG-078 review 2

Branch eng-078-auto-pull-main, tip 3b91b612737e18cc44889e0ac57c00b7c2a063f5, base origin/main. Full
review (this gate bounced rework 1). Type: Chore. Risk: standard.

**Verdict: REQUEST CHANGES** (one text-only finding)

## Rework 1 required fixes

| Fix | Landed | Evidence |
|-----|--------|----------|
| Guard output assigned to a variable before the test; exit-status line in the header; a test for it | yes | pull-main.sh:37-38 (`marker_path=$(...)`), :44-45 (`changes=$(...)`); header :20-21; `test_a_failing_git_guard_stops_the_script_without_pulling` (test_pull_main.py:95-103). It corrupts `.git/index` so `git status` fails. With the old `[[ -z $(g status ...) ]]` the script would go on to fetch, then `merge --ff-only` would fail on the bad index and print `skipped: pull failed` with exit 0. That fails both `assertNotIn(returncode, (0, 2))` and `stdout == ""`. The implementer's mutation record agrees. |
| `--no-auto-maintenance` on the fetch | yes | pull-main.sh:47 |
| manage.md denied/nonzero sentence, verbatim | yes | manage.md:808 matches the ticket text character for character |

## Blocking findings

1. `CHANGELOG.md:9-10` - contract (text) - the entry says the reconcile "files the pull handoff only
   when it skips or `bot/` changed". After rework 1, manage.md:808 also files that handoff when the
   call is denied or exits nonzero, and pull-main.sh:20-21 now has a nonzero exit for a failing git
   guard. So "only when it skips" is no longer true. LESSONS.md (CHANGELOG.md paths) says to reread
   the whole entry after every rework and fix any clause the branch no longer matches.
   - Direction: replace the sentence "The manager's reconcile runs it, where the plugin runs from the
     main checkout, when a merged PR changed a plugin directory, and files the pull handoff only when
     it skips or `bot/` changed." with, verbatim:
     "The manager's reconcile runs it, where the plugin runs from the main checkout, when a merged PR
     changed a plugin directory, and files the pull handoff only when it skips, exits nonzero, or is
     denied, or when `bot/` changed."
   - Facts kept: the reconcile runs it; only where the plugin runs from the main checkout; only when a
     merged PR changed a plugin directory; it files the handoff on a skip; it files the handoff on a
     `bot/` change. Added: a nonzero exit and a denied call (manage.md:808).
   - Leave the rest of the entry as it is. "exits 0 for all three" refers to the three printed forms
     and is still true.

## Spec gaps

None.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Clean checkout behind origin: prints `pulled` with the old and new tip; HEAD equals origin | pass | pull-main.sh:50-60; `test_fast_forwards_a_clean_checkout_behind_origin` |
| 2 | Already current: prints `current`, nothing changes | pass | pull-main.sh:52-55; `test_current_changes_nothing` (full snapshot) |
| 3 | Nine skip rows: status word, category, exit 0, nothing changed | pass (by reading) | `PullMainSkipTest.CASES`, 9 rows, each snapshot-compared. Guards unchanged since review 1 apart from the variable assignment, which keeps the same decision on success. |
| 4 | Untracked files do not block; an untracked file the pull would overwrite causes a skip and survives | pass | test_pull_main.py:74-89 |
| 5 | No merge commit; no other branch changed | pass | `merge --ff-only` only; `--merges` count asserted; `refs/heads` in the snapshot |
| 6 | Passing the state dir acts on the code repo | pass | `PullMainStateDirTest` |
| 7 | manage.md step 0.2 text | pass | manage.md:801-808, which now includes the denied/nonzero rule |
| 8 | allow coverage; plain allow.sh prints the rule | pass (by reading) | allow.sh:55; the call form has no prefix; the base-rules test was extended |
| 9 | allow.sh header, init.md, upgrade.md name pull-main; no count of lookups; pre-existing tests keep their assertions | pass | allow.sh:8, init.md:168, upgrade.md:31, :36 ("the other lookups"), :39, :49. The only pre-existing assertion change is `len(calls)` 6 -> 7, from the test's own extended input, which the ticket allows. |
| 10 | bash -n and shellcheck -S warning; commands.acceptance | lint pass; acceptance unverified | `commands.lint` exit 0 at the tip (shellcheck present). Acceptance is not run by review; the implementer reports 357 OK. |
| 11 | No INVARIANTS.md regressions | pass | See below |

Chore check: no pre-existing test assertion changed outside the ticket's rule. The only owner-visible
change is the scoped auto-pull.

## Invariants touched

- **Rules agree across agents**: holds. The denied/nonzero rule follows the pattern manage.md already
  uses (manage.md:26-36). A grep of agents/, commands/, pipelines/, references/, and docs/ finds no
  other statement of the pull handoff. The allow-rule lists agree across allow.sh, init.md, and
  upgrade.md.
- **Merging stays gated**: holds. No `gh pr` call.
- **Plugin paths stay portable**: holds. The call uses `${CLAUDE_PLUGIN_ROOT}`.
- **State upgrades are never skipped**: not touched. No REPO.md field or format change.
- **No owner answer is lost**: not touched.

## spec-checklist

- Key surfaces: untouched.
- Out of scope: nothing implemented. The bot restart and prompt reload stay manual.
- No invented constant answers an open question.
- Names state intent.
- Rules agree.
- No new `gh pr` calls.
- `${CLAUDE_PLUGIN_ROOT}` is used.

## REPO.md Review checklist

- Every diff:
  - no REPO.md field change, so no migration is needed;
  - `${CLAUDE_PLUGIN_ROOT}` is used;
  - rule consistency checked;
  - the CHANGELOG entry is present but stale (finding 1).
- Engine prompts:
  - the reconcile step reads `$FACTORY_DIR`, which manage.md already defines;
  - the denied and nonzero paths are now stated;
  - nothing needs a dialog or a write outside the repo, apart from the intended pull of the main
    checkout.
- Scripts:
  - every decider of the destructive `merge --ff-only` now fails closed: the marker and status
    guards stop the script under `set -e`; symbolic-ref, fetch, and merge-base failures skip;
  - the usage header matches the parsing;
  - every git command runs in the resolved `$repo`;
  - no systemd or PATH dependency beyond the existing scripts';
  - no staging.
- Bot, Hook: not touched.

## Lint

`commands.lint`: clean (exit 0).

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

1. The header's new clause at pull-main.sh:21 ("git's own nonzero status when a git command that
   guards the pull fails") is broader than the code. Failures of `symbolic-ref` (:40), `fetch` (:47),
   and `merge-base` (:52, :56) still print a `skipped` line and exit 0. A failing `symbolic-ref` for a
   reason other than a detached HEAD is reported as "detached HEAD". Both fail closed, and manage.md
   treats a skip and a nonzero exit the same, so nothing goes wrong. A tighter wording would be "when
   the marker or tracked-change check's git command fails".
2. No test covers a failure of the marker guard's `rev-parse --git-path` (pull-main.sh:37). That
   command can hardly fail while `code-repo.sh` and the `rev-parse --git-dir` check before it
   succeed, so it is reasonable to leave untested.
3. manage.md:808 and upgrade.md:31, :39, :49 run well past the file's roughly 100-column wrap. The
   manage.md line is the verbatim text from rework 1; rewrapping it would not change the words.
4. Carried from review 1, still open:
   - the `setattr`-generated skip methods (test_pull_main.py:175-177) instead of the repo's `subTest`
     table style;
   - the mid-pass version skew after a pull;
   - git's stderr is discarded on `pull failed`.

## Coverage

- Read in full:
  - scripts/pull-main.sh;
  - tests/acceptance/test_pull_main.py;
  - the full branch diff of CHANGELOG.md, commands/init.md, commands/manage.md, commands/upgrade.md,
    scripts/allow.sh, and tests/acceptance/test_allow_coverage.py;
  - manage.md:20-40, for the convention on denied calls.
- Loaded: REPO.md, LESSONS.md, INVARIANTS.md, spec-checklist.md.
- Not run, per role: the acceptance suite.
- No LSP was available.
