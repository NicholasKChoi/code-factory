# PR #166 rebase 2

Branch eng-113-guide-flow-files, standalone, base main.

- Rebased 1 own commit onto origin/main. No conflict arose (git auto-merged CHANGELOG.md); the diff vs main shows main's entries intact plus this branch's 3-line entry.
- Old head a286e797a22f3b9ddd4381afc36145c7d94e10f0, new head 6f43f63563e962e03ae6d57eb7b14ea1ca08a146.
- Verified: origin/main is an ancestor; `origin/main..HEAD` is exactly the one own commit; only CHANGELOG.md and docs/guide.md differ from main.
- Force-pushed with lease. PR base unchanged (main). No stack, no footer.
- Scratch checkout rebase-eng-113-guide-flow-files removed after the report (see below if deferred).
