# ENG-005 spec gate 3

Verdict: READY

Delta check at origin/main (d0b15a2, unchanged since gate 2), against the ticket after Re-spec 3, design/M1.md, and the local branch tip `eng-001-acceptance-harness-fixture`.

## Gate 2 gap

Closed. The post-conversion criterion now says `<code repo>/.git/worktrees` holds no entry for any converted or removed worktree and that the empty directory may remain. That matches Scope and the design, which `rm -rf` only `<common>/worktrees/<name>`. I confirmed in gate 2 that `rm -rf` leaves the parent directory. Criterion 1 still covers the specific `worktrees/<name>` removal, so the two do not conflict.

## Changed lines

- Fixture note: `fixture.py:100` builds the path as `<root>/<branch or "scratch-legacy">`, and `test_fixture.py:140` asserts it. So `legacy_worktree(None)` always lands at `<root>/scratch-legacy`, and the note is correct.
- Broken-link criterion with an unparseable `.git` file: design row "broken link (gitdir missing)" prints `skipped <path> (broken worktree link)` and then a `cleanup:` line. Treating a `.git` file with no parseable `gitdir:` line the same way keeps the closed list of four skip reasons and matches the judging order. It does not contradict the design or any other criterion.

No new gaps. The other checks (grounding, size, invariants, risk, On merge, docs, unverified assumptions, no overlap) are unchanged from gate 2.

## Notes

- ENG-003 was `needs_spec` with no branch at gate 2. The helper names in checkout.sh therefore still cannot be spot-checked. The ticket leaves the names to the implementer, so this does not block.
