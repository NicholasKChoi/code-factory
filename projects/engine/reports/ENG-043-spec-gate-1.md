# ENG-043 spec gate 1

**Verdict: READY**

Checked at origin/main (after `git fetch origin`).

## Verified
- `agents/tech-lead.md:156` has `<!-- <stackMarker> -->` in the PR body template. Step 6 (line 123) introduces the footer.
- `agents/rebase.md` Bookkeeping step 2 (line 52) uses the same placeholder.
- `templates/PROJECT.md:11` defines `stackMarker: cf-stack`. No REPO.md field exists.
- `references/common.md` skips PROJECT.md for rebase and says to read anything else when the instructions name it. Reading one named field is consistent with that.
- rebase already uses `$PROJECT_DIR` (the checkout.sh calls), so the path exists in its launch.
- `commands/manage.md` "Rebases" (line ~983) launch text does not mention the marker. No contradiction.
- Wording only, so risk low, on-merge none, and no unverified assumptions are all right. No INVARIANTS.md regression is visible.

## Gaps
None.

## Notes (non-blocking)
- CLAUDE.md requires a `## Unreleased` entry in `CHANGELOG.md` for each change. Scope does not list it, so the implementer should add one.
- The "no agent or command text describes it as a REPO.md value" criterion is a doc-wording search, which is allowed. Today no such text exists beyond the bare placeholder.
- Criterion 3 passes if the rebase wording names the single `stackMarker` field read and does not claim a full profile load. If the implementer wants the table to be explicit, add a "plus `stackMarker` for the footer" note to the common.md rebase row (optional).
