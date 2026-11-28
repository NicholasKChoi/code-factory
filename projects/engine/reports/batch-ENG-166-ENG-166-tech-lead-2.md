# Tech-lead report: batch ENG-166-ENG-166

Decision: no blockers, no untested hotspots. Draft PR opened.

- https://github.com/NicholasKChoi/code-factory/pull/229, base main, new, head ab86c279e7ea99d1da01dd77db6b5389a2ad6bb8

Merge risk: **medium** - adds a public CLI subcommand to scripts/pr.sh (additive, backward-compatible, revert undoes it) and changes the rebase agent's PATCH path.

Review focus:
- scripts/pr.sh:132-165 - a wrong splice or a failed read treated as success sends a truncated body to a live PR - pinned by tests/acceptance/test_pr.py test_failed_read_sends_no_patch and test_splice_cases.

Reviewed: origin/main...ab86c27 (4 commits), 5 files, +187/-12 (CHANGELOG.md, agents/rebase.md, docs/guide.md, scripts/pr.sh, tests/acceptance/test_pr.py).

Notes (non-blocking):
- When the marker is absent the footer is appended with no separating newline or blank line. The footer file starts with the marker comment, so the rendered body is unaffected.
- Preview checks cover the two unverified assumptions (gh body read and PATCH round-trip).
