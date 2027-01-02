# batch ENG-330-ENG-333 tech-lead 3

## Decision

NEEDS_SPEC. No blockers. One untested hotspot in ENG-333, so nothing was pushed and no PRs were opened or touched.

ENG-333's urgent rule says an interrupted drive, or one ended with class `cap`, posts at once even when a digest is in use. No test pins that. I checked it with a mutation in the scratch: I changed `bot/run.py:546` `urgent()` to `return end.end == "ended" and end.cls == "stop"`, so interrupted and cap notices go into the digest. All 40 tests in `tests/acceptance/test_drive_end_sweep.py` still passed. The file was then reset and `git diff --exit-code` came back clean.

This is the milestone's safety contract: "A stop, cap, or interrupted drive is never delayed by batching." Only `stop` is pinned under a digest (`DigestRestartTest.test_an_urgent_end_stopped_after_its_post_leaves_no_entry_for_a_digest`). `PostTest` covers interrupted and cap, but it runs with no digest, so it takes the path where every notice posts at once. If cap or interrupted were dropped from `urgent()`, the owner would learn of a crashed or capped drive up to 60 minutes late.

## What I reviewed

All three tasks are standalone on `origin/main` (880eafd5). Each diff against `origin/main` holds only its own task's commits.

- ENG-330 `eng-330-trust-rule-issue-readers` at d66c60ecd57ab20dc42676e54c80f0e02228160f, `origin/main...d66c60ec`, 3 commits. It changes `scripts/trust.py` (new), `ghapi.py`, `discovery.py`, `brief.py`, `start-pass.py`, `run-pass.py`, `allow.py`, `agents/discovery.md`, `commands/plan.md` and `pipelines/discovery.md`. Reviewable: +201/-29 (tests excluded).
- ENG-332 `eng-332-board-digest-auto-fields` at 54a546307276a4932c7cd11c2e51d79ab3199165, 4 commits. It changes `bot/board.py`, `migrations/025-board-digest-fields.py` (new), `templates/QUESTIONS.md` and `templates/REPO.md` (stateVersion 25). Reviewable: +121/-2 (tests excluded).
- ENG-333 `eng-333-drive-notices-digest` at e60c851f7b1ae5a8c71189e4ff309333a60eaf0f, 4 commits. It changes `bot/run.py` and `docs/guide.md`. Reviewable: +262/-54 (tests excluded).

Checks made:
- INVARIANTS.md:
  - Rules agree across agents: the discovery agent, plan command and run-pass ticket prompt all read an issue only through `trust.py issue`, and all handle exit 3 the same way.
  - State upgrades are never skipped: ENG-332 ships migration 025 and bumps stateVersion to 25.
  - Merging stays gated: no PR create, ready or merge calls were added.
  - Plugin paths stay portable: `${CLAUDE_PLUGIN_ROOT}` is used in the prompts.
  - No owner answer is lost: answer paths are untouched.
- Milestone M8 Safety and contracts:
  - The trust rule fails closed. A GhError, a passed deadline, or a permission answer that is not a string counts as untrusted, is cached, and is counted.
  - The urgent path covers every drive-end `stop` class, because `drive-end.py` `STOP` matches any `stopped ...` line. Only its test coverage is missing (above).
- The `drive_notice`, `drive_end_sweep` and `request_loop` changes have no external callers outside `bot/run.py`.
- `run-pass.py` extras are in memory only, so renaming the `repo` key to `factory` breaks no persisted state.
- No ticket `Source` names a `GitHub issue #<n>`, so no Fixes or Refs lines apply.

Merge risk I would write once the gap is closed (for the manager's later run):
- ENG-330: high. It is security-relevant code: it decides whose GitHub text reaches an agent.
- ENG-332: high. A migration rewrites every user's QUESTIONS.md preamble and sets stateVersion 25, which a revert does not undo.
- ENG-333: medium. It changes the owner-facing drive notices in the bot's request loop. The change is backward-compatible, and a revert restores one post per notice. Notices held in `drive-digest.json` at the moment of a revert would never be posted.

The Review focus entries I checked are pinned by assertions:
- `scripts/trust.py:58-84`: `TrustTest` rule rows, failed and malformed lookups, cache.
- `scripts/discovery.py:87-93`: `test_standalone_is_due_early_only_for_a_trusted_newer_issue`.
- `migrations/025-board-digest-fields.py:30-60`: `test_a_board_lacking_both_fields_gets_them_before_thread_and_a_second_run_changes_nothing` and `test_items_and_next_are_unchanged_...`.
- `bot/run.py` `DriveDigest.remove` and `flush_digest`: `test_an_entry_held_or_replaced_while_the_digest_posts_stays_pending` and `test_a_failed_digest_post_keeps_the_file_and_the_next_sweep_posts_it_once`.

## Non-blocking notes

- ENG-330: `Trust` takes `<host>/<owner>/<name>` only. Every caller builds the slug from REPO.md `host` and `repo`, so the default-host `<owner>/<name>` form that `ghapi` accepts is never passed.
- ENG-330: whether the permission endpoint answers a token with less than push access is untested in production (it is a ticket Unverified assumption). If it refuses, that fails closed, so members would silently count as untrusted; watch the `untrusted issues: <k>` counts after merge.
- ENG-333: `flush_digest` posts through the first served project's transport. When projects post to different channels, a digest spanning several projects goes only to that first channel, as the design says.

## Spec gaps
- ENG-333 - bot/run.py:545-546, 687 - `urgent()` could lose the `interrupted` or `cap` case and every test still passes, so a crashed or capped drive's notice would wait up to 60 minutes in the digest, breaking the milestone rule that a stop, cap, or interrupted drive is never delayed by batching (checked: a mutation to `end.end == "ended" and end.cls == "stop"` leaves all 40 tests in tests/acceptance/test_drive_end_sweep.py green) - add table rows to tests/acceptance/test_drive_end_sweep.py, run through `run_digest` with a clock that never reaches DIGEST_QUIET or DIGEST_HOLD (e.g. times [T0]): one log ending `stopped at the 20-pass cap` plus `ended`, and one old log with no `ended` line and no drive lock (interrupted). Each case first holds a pause entry for the same log. Expected: each posts one message in its own sweep (`drive stopped` / `drive interrupted` heading) and the pending file no longer holds that log. The cases must fail when either class is removed from `urgent()` [mechanical]

## Verdict
verdict: NEEDS_SPEC
