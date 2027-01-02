# batch ENG-330-ENG-333 tech-lead 6

## Decision

OPENED. I found no blockers and no untested hotspots. The spec gap from tech-lead-3 is closed. ENG-333's new commit bb95bf0d adds `DigestUrgentTest`. I mutation-checked it in the scratch:
- Removing `cap` from `urgent()` (`bot/run.py:546`) fails the `[cap]` subtest.
- Removing the `interrupted` clause fails the `[interrupted]` subtest.
- Each mutation was reset afterwards, and `git diff --exit-code` came back clean.

All 41 tests in `tests/acceptance/test_drive_end_sweep.py` pass at the tip.

All three tasks are standalone on `main` and new. There were no open PRs for them before this run. Each branch was pushed with `push.py`, its draft was opened with `pr.py create`, and its body was set with `pr.py body`.

## Opened PRs (bottom to top)

### ENG-330: https://github.com/NicholasKChoi/code-factory/pull/456
Base `main`, new, head d66c60ecd57ab20dc42676e54c80f0e02228160f.

## Merge risk
**high** - security-relevant code: this decides whose GitHub text reaches an agent, and a wrong rule either leaks untrusted text into prompts or silently hides members' issues.

## Review focus
- [`scripts/trust.py:58-84`](https://github.com/NicholasKChoi/code-factory/pull/456/files#diff-85be646320f88744f2732e63144ca571bcfe0fe41ef5e856b596f2eb566d9aa1R58-R84) - a rule order or association mistake would pass a `CONTRIBUTOR`'s or read-only member's issue text to an agent, or a lookup failure that is not treated as untrusted would do the same - check that rules 1 to 5 apply in order, that only `MEMBER`/`COLLABORATOR` are looked up, and that every failure path returns False and counts - pinned by [`tests/acceptance/test_trust.py`: test_each_rule_decides_and_only_members_and_collaborators_are_looked_up, test_a_failed_or_formless_lookup_is_untrusted_counted_and_never_retried](https://github.com/NicholasKChoi/code-factory/pull/456/files#diff-f39ca2f8239de76aef7128c0d14f335993e5b0d5511819f9acaf8aa3c1503350R39-R75)
- [`scripts/start-pass.py:115-121`](https://github.com/NicholasKChoi/code-factory/pull/456/files#diff-22aad255b3cf1e9c2773f8fcde6e9325e7abf63185b39edb4811f56a56d03caeR115-R121) - `--issue` would turn a stranger's or read-only member's issue title into a backlog item and start a ticket from it - check that the gate runs on the fetched issue before its title is used - pinned by [`tests/acceptance/test_start_pass.py`: test_issues_that_stop](https://github.com/NicholasKChoi/code-factory/pull/456/files#diff-67e61cbddff795248a27ce33fc40d58b5c5d20995d8761ebaf289e1fcf5b8aaaR174-R181)
- [`scripts/discovery.py:86-93`](https://github.com/NicholasKChoi/code-factory/pull/456/files#diff-302049975d1df8fb44de5fa7a3b7abb746fd9202380d32b9aff41e30258743c8R86-R93) - an untrusted issue above the watermark would make `standalone` due at every drive-loop start, so anyone could trigger discovery runs - check that `new_issue` reads only the trusted list - pinned by [`tests/acceptance/test_discovery.py`: test_standalone_is_due_early_only_for_a_trusted_newer_issue](https://github.com/NicholasKChoi/code-factory/pull/456/files#diff-b5411c7602403e66529f22569d5384c0e3f7c2d780124c184afce921088ec7b9R166-R175)

### ENG-332: https://github.com/NicholasKChoi/code-factory/pull/457
Base `main`, new, head 54a546307276a4932c7cd11c2e51d79ab3199165.

## Merge risk
**high** - a state migration rewrites every user's QUESTIONS.md preamble and sets `stateVersion` 25, which a revert does not undo.

## Review focus
- [`migrations/025-board-digest-fields.py:29-59`](https://github.com/NicholasKChoi/code-factory/pull/457/files#diff-cbc8736e5779bc2bb7816e0d92af88580d12f25e59ebd416b3c76cc58a55e9deR29-R59) - a wrong block boundary would insert the lines into an item, or past the preamble, on every user's board, and a second run would insert them again - check that the search stops at the first `## Q<n>:` item, that the block ends at the first blank or unindented line, and that lines already present are skipped - pinned by [`tests/acceptance/test_board_digest_migration.py`: test_a_board_lacking_both_fields_gets_them_before_thread_and_a_second_run_changes_nothing, test_items_and_next_are_unchanged_and_an_older_template_board_parses_with_the_same_render](https://github.com/NicholasKChoi/code-factory/pull/457/files#diff-3280f9b47f6702adf57a5fa2acad9e7d3f644c5455b3619f3ede8e22dfb95934R68-R114)

### ENG-333: https://github.com/NicholasKChoi/code-factory/pull/458
Base `main`, new, head bb95bf0df0bf21fd3f6f0dd0cf16b5f2057d6350.

## Merge risk
**medium** - it changes the owner-facing drive notices in the bot's request loop and adds a persisted pending file. It stays backward-compatible, and a revert restores one post per notice, though any notices held in `drive-digest.json` at revert time are never posted.

## Review focus
- [`bot/run.py:545-546`](https://github.com/NicholasKChoi/code-factory/pull/458/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR545-R546) - if a class drops out of `urgent()`, a crashed or capped drive's notice waits up to 60 minutes in the digest - check that interrupted, stop and cap all post at once - pinned by [`tests/acceptance/test_drive_end_sweep.py`: test_a_cap_or_interrupted_end_posts_in_its_own_sweep_and_drops_its_held_pause_entry](https://github.com/NicholasKChoi/code-factory/pull/458/files#diff-3b468986682946c6ea5a76a967f68fd698383f0215e6c30646a36a980c65ec99R943-R957)
- [`bot/run.py:526-534`](https://github.com/NicholasKChoi/code-factory/pull/458/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR526-R534) - removing entries by path rather than by identity would drop a notice that was held or replaced while the digest post was in flight, so the owner never hears of it - check the `is entry` test and the window reset to `since` - pinned by [`tests/acceptance/test_drive_end_sweep.py`: test_an_entry_held_or_replaced_while_the_digest_posts_stays_pending](https://github.com/NicholasKChoi/code-factory/pull/458/files#diff-3b468986682946c6ea5a76a967f68fd698383f0215e6c30646a36a980c65ec99R794-R808)
- [`bot/run.py:761-781`](https://github.com/NicholasKChoi/code-factory/pull/458/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR761-R781) - a failed post that still cleared the file would lose every held notice, and a post that did not clear it would repeat the digest on each sweep - check that entries are removed only after a successful post - pinned by [`tests/acceptance/test_drive_end_sweep.py`: test_a_failed_digest_post_keeps_the_file_and_the_next_sweep_posts_it_once](https://github.com/NicholasKChoi/code-factory/pull/458/files#diff-3b468986682946c6ea5a76a967f68fd698383f0215e6c30646a36a980c65ec99R784-R793)

## What I reviewed

All three branches are based on `origin/main` 880eafd5. Each diff against that base holds only its own task's commits, so the stack check passed.
- ENG-330 `origin/main...d66c60ec`, 3 commits: `scripts/trust.py` (new), `ghapi.py`, `discovery.py`, `brief.py`, `start-pass.py`, `run-pass.py`, `allow.py`, `agents/discovery.md`, `commands/plan.md`, `pipelines/discovery.md`. Reviewable +201/-29 (tests excluded). The tip is unchanged since tech-lead-3.
- ENG-332 `origin/main...54a54630`, 4 commits: `bot/board.py`, `migrations/025-board-digest-fields.py` (new), `templates/QUESTIONS.md`, `templates/REPO.md` (stateVersion 25). Reviewable +121/-2. The tip is unchanged since tech-lead-3.
- ENG-333 `origin/main...bb95bf0d`, 5 commits: `bot/run.py`, `docs/guide.md` (plus tests). Reviewable +262/-54. The only change since tech-lead-3 is the test-only commit bb95bf0d.

Checks:
- INVARIANTS.md:
  - Rules agree across agents: every issue reader goes through `trust.py issue` and handles exit 3 the same way.
  - State upgrades are never skipped: migration 025 ships with the stateVersion bump to 25.
  - Merging stays gated: the batch adds no PR create, ready or merge calls.
  - Plugin paths stay portable: the prompts use `${CLAUDE_PLUGIN_ROOT}`. The absolute path in the run-pass prompt is built at runtime, not committed.
  - No owner answer is lost: no answer path is touched.
- M8 rules:
  - The trust rule fails closed.
  - A stop, a cap, or an interrupted drive is never held, and this is now pinned.
  - ENG-332's migration took the next free number per its ticket, even though the design's Layouts say 026.
- No ticket `Source` names a `GitHub issue #<n>`, so no Fixes or Refs lines apply.
- No graph row with a PR depends on these tasks, so each stack footer lists only its own PR.

## Non-blocking notes

- ENG-333: suppose a pause notice is held and the same log later ends with no news for the owner (`news_for_owner` false). The held pause entry stays, and the digest later reports a pause that is already over. This is a stale but harmless message; no wrong action follows from it.
- ENG-330: `Trust` accepts only `<host>/<owner>/<name>`. Every caller builds that form from REPO.md `host` and `repo`.
- ENG-330: whether the permission endpoint answers for a token without push access is untested in production (it is a PR Preview check). If the endpoint refuses, the gate fails closed and members silently count as untrusted. Watch the `untrusted issues: <k>` counts after merge.
- ENG-333: `flush_digest` posts through the first served project's transport, as the design says.
- Each PR body ends with the Claude Code attribution line, placed just above the stack footer marker.

## Verdict
verdict: OPENED
pr: ENG-330 456 d66c60ecd57ab20dc42676e54c80f0e02228160f new
pr: ENG-332 457 54a546307276a4932c7cd11c2e51d79ab3199165 new
pr: ENG-333 458 bb95bf0df0bf21fd3f6f0dd0cf16b5f2057d6350 new
