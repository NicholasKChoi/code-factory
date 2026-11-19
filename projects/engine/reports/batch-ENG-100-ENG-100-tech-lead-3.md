# Tech-lead gate: batch ENG-100-ENG-100

**Decision: OPENED** (no blockers, no untested hotspots)

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/156 - base `main` - **new** - head `a46bb91c55e07d15f87c452c57cf78a25d344a4d` (draft; body set with `pr.sh body`)

### Merge risk
**high** - changes the duplicate rule of `intake.add`, which the existing Discord slash commands read, and widens the always-allowed permission set in `allow.sh`; a revert undoes both.

### Review focus
- [`bot/intake.py:64-89`](https://github.com/NicholasKChoi/code-factory/pull/156/files#diff-33d012164a90e650fc58c8c787bae720532c6ffb0a66d17c3e9b0ecabf4bb6a3R64-R89) - a duplicate check that reads BACKLOG.md outside `board.locked`, or matches too loosely, drops an owner's item filed from Discord or a session at the same moment - check the read, the per-line compare, and the replace all sit inside one lock - pinned by [`bot/tests/test_intake.py`: test_add_under_the_lock_sees_the_same_item_written_meanwhile](https://github.com/NicholasKChoi/code-factory/pull/156/files#diff-14ea048f14b8bcb0646856af704d6615c2c5ca7e79fa4c8ce55b053f22fb13d7R102-R112) and [`bot/tests/test_intake.py`: test_other_tag_or_an_extended_text_is_not_a_duplicate](https://github.com/NicholasKChoi/code-factory/pull/156/files#diff-14ea048f14b8bcb0646856af704d6615c2c5ca7e79fa4c8ce55b053f22fb13d7R63-R81)
- [`scripts/control.py:131-142`](https://github.com/NicholasKChoi/code-factory/pull/156/files#diff-83830c3f6373937238f7138bde5145e62b9808060f7499383f07e1a9c60a7192R131-R142) - writing the request before the lock check, or refusing only on some lock shapes, queues a second manager onto a project an interactive session holds - check the refusal returns before `write_request` and keys on `kind == "interactive"` of a live lock only - pinned by [`tests/acceptance/test_control.py`: test_interactive_holder_refuses_with_its_summary_and_writes_nothing](https://github.com/NicholasKChoi/code-factory/pull/156/files#diff-76e71733272dbd6bf70c8c8a276715f2d4971bd08eba5e97914afea0679971ecR105-R144)
- [`scripts/allow.sh:61`](https://github.com/NicholasKChoi/code-factory/pull/156/files#diff-3bb3a9542c600ed48ac06743f8d667e07a8589f1eac11f8390a0c97cc4933615R61-R61) - a headless pass may now run `control.py` without approval, which appends to BACKLOG.md and leaves drive requests; it never calls `gh` - check the rule is scoped to `python3 <scripts>/control.py` - pinned by [`tests/acceptance/test_allow_coverage.py`: test_rules_parse_for_every_bash_and_python_rule](https://github.com/NicholasKChoi/code-factory/pull/156/files#diff-b15b8d13bf139dbba04fbc06aa2116af884ba183e70649155d45ef5fce399301R154-R159)

## What was reviewed

- Range `927ac14f6d99cd3ceebc6e331f8f92be2d57a288...a46bb91` (one commit, `origin/main` merge base), scratch `worktrees/tech-lead-ENG-100-ENG-100`.
- Files: `scripts/control.py` (+180), `bot/intake.py` (+44/-10), `scripts/allow.sh` (+5/-4), `CHANGELOG.md` (+12), tests `bot/tests/test_intake.py` (+101), `tests/acceptance/test_control.py` (+378), `tests/acceptance/test_allow_coverage.py` (+1). Total +721/-14; reviewable +229/-14.
- Checked against INVARIANTS.md (Merging stays gated: no `gh` call; No owner answer is lost: read, duplicate check, and replace stay inside one `board.locked`), M2 Safety and contracts (`drive` goes through `lock.sh status` before any write), and PROJECT.md Open questions (none).
- Checked `intake.state_dir` against `lock.sh`/`drive-loop.sh` (`${XDG_STATE_HOME:-$HOME/.local/state}`, empty treated as unset) and the request key against `drive-loop.sh` (sha1 of the realpath, first 16 hex): they match. Nothing in `commands/`, `agents/`, `pipelines/`, or `scripts/` reads the `(owner via Discord` label.
- Stack check: one member on `main`, its diff holds only its own task. No existing PR, so the task was new. Pushed with `push.sh`, opened with `pr.sh create`. No issue line (the ticket's Source names no `GitHub issue #<n>`).

## Non-blocking notes

- `intake.add` duplicate check (`bot/intake.py`): a summary that itself contains ` (owner via ` is cut at that point, so it could match an existing shorter item and be dropped as a duplicate. No production caller is cited that builds such text in practice (only owner-typed summaries reach it), so it is a note only.
- `control.py fit` (`scripts/control.py:44-49`): when the fixed head and tail alone pass 1900 characters (only with a very long plugin or project path), the reply still goes over the cap. This is unrealistic for real paths.
- The duplicate rule now compares whole bullet lines, so a bullet the manager later rewrites with a prefix no longer counts as a duplicate, and a repeat filing is appended. That is the benign direction: nothing is dropped.
- `drive` checks the lock and then writes the request, so an interactive session can acquire the lock in between. That is acceptable: `drive-loop.sh` takes the lock itself through `lock.sh acquire`, so a second manager is still refused.
