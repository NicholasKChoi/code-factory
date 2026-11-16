# PR 93 rebase 1

Branch eng-044-stacked-sync-lower-rework-copies, single PR, base main (unchanged).
Rebased 3 own commits onto origin/main 1494182 (fork point 4e8a59d). Force-pushed with lease.

- Old head: e9a05385ede683752451d4bd391712b16ecb1f68
- New head: 8ada3709c127b43df088a447d27c2e5a97a3be2b
- Own commits: 86399ce, bb21682, 8ada370 (verified origin/main..HEAD shows exactly these)

Conflict: commands/manage.md, simplify step (first commit). Main added a sentence about the replay guard
(exit 4) after the update-task rebase; the PR added the sentence about the dropped upper commit and
`rebase --abort`. Resolved by keeping both, main's sentence first. Later commits applied cleanly.
No footer change (not a stack). CI not run by me.
