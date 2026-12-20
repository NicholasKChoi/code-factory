# ENG-250 spec-gate report (6)

Base `origin/main`. ENG-246 (`rework`) and ENG-247 (`tested`) are not integrated. I read `scripts/state.py` at the ENG-246 branch tip: `graph`, `deps`, `checkpoint`, `recorded_head` and `update_checkpoint(project, fn)` exist and match how the ticket uses them. I read `commands/manage.md` at the ENG-247 tip: the quoted step 2 to 4 sentences are there, some wrapped across lines ("step 1 Risk", "step 1 decides update", "take a fresh pre-call record", "never a base-only branch", "a task skipped in step 1", "not pushed and is not synced here", "contains any base-only"). `ticket-lint.py` printed only warnings: sibling-overlap, LOC 430, and review-only on criteria 89 and 90.

Re-spec 2 closed the gaps of report 4. Depends on now names ENG-247. `order` writes the sync record and `members` runs the own-commit check, so the own-commit hotspot has tests. `design/M6.md` is in On merge. The two remaining prose hand-offs state why no test sees them and what bounds a slip. I accept that under item 16.

I checked these:
- **Sync record location:** `checkout.sh` `walk_checkouts` skips non-directories and `clean` removes only `.tmp-<slug>@*`, so a plain file under `worktreeRoot` is safe. `worktrees` is gitignored in the state dir.
- **Doc sites:** the search of `agents/`, `docs/`, `references/`, `README.md`, `scripts/` and `templates/` found no stale statement beyond the listed ones. `docs/guide.md` line 586 and `run-pass.py`'s fast path are the out-of-scope rule.
- **Other callers:** `commands/manage.md` lines 1609, 2026, 2063 and 2080 are other callers of the pre-call record, correctly left alone.
- **Overlap with ENG-255:** its Risk and model choice rewrite keeps the batch-risk paragraph, so this ticket's parenthetical edit there is not throwaway.
- **Overlap with ENG-249:** it keeps the Checkouts scratch-name table, so the tech-lead row edit is not throwaway.
- **Invariants:** the names match INVARIANTS.md (`scripts/state*.sh` does not match `state.py`).

## Notes

- `commands/manage.md` is a hub file, so the sibling-overlap warnings with ENG-248, ENG-249, ENG-252 to ENG-255 are accepted. ENG-247 is covered by Depends on. ENG-248 and ENG-249 edit other sections.
- Unverified assumptions could also name that `checkout.sh task` fetches `origin/<branch>` before `members` reads it. The ticket relies on this per `references/common.md`. The tests simulate it by moving refs, so it is only a note.
- `Scratch.stub_gh` is a fixed-stdout stub, so the test-local recording stub the ticket calls for is needed.

## Spec gaps

- Acceptance criteria (items 2 and 16) - Scope says a failed sync-record write is exit 2 with nothing on stdout, before any `gh` call. No criterion tests it. If a failed write were ignored, the own-commit check would run against a stale or absent record, and an unrecorded record can let a task whose own commits changed be pushed. Scope states the case and the implementer would guess the test. Fix: add a criterion that with an unwritable record path (for example a `worktreeRoot` that is a plain file), `order` exits 2 with empty stdout and with the recording `gh` stub called zero times, and the second `members` call sees no record. [mechanical]
- Acceptance criteria 81 to 84 (items 2 and 16) - the membership decision table has branches no criterion names a test for: a PR-less candidate that leaves `dep-open` or `dep-status <id> <status>`; a same-head candidate that leaves `dep-status` or `dep-moved`; an update's `dep-status`; one base-only branch needed by two updates printing a single `base-only` line; and an update's `<base>` being a base-only branch. A silent mistake in any of them changes which commits a PR gets. The Scope rules state each, but the implementer picks which to test. Fix: add a criterion requiring one table-driven test row per (new, update, skip) path times its `leave` reason in Scope's Rules, plus one row for a base-only branch shared by two updates (one `base-only` line) and one for an update whose `<base>` is its base-only dependency's branch. A row fails when the printed line differs. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
