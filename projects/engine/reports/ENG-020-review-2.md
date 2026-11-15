# ENG-020 review 2

Verdict: APPROVE
Branch eng-020-pr-edit-api-fallback, tip 01d0d21, delta from e865330 (text-only rework).

Required fixes:
- Body read with `--jq .body`, replace the marker-to-end block, temp file, PATCH `-F body=@<file>`: landed in agents/rebase.md:52-56. Facts kept: read before write, marker-to-end only, append when the marker is missing, temp file, same PATCH form, bare `#<n>` entries.
- CHANGELOG line updated to `gh pr view <n> --json body --jq .body`: landed (CHANGELOG.md:5).
- Long line rewrapped: the new lines are 100 columns or fewer.

The delta touches only agents/rebase.md and CHANGELOG.md, and nothing else.

Acceptance criteria: all pass, including the rebase footer criterion that failed in review 1.
Invariants: unchanged, hold.
Bot and lint: not applicable (same as review 1).

Notes: the line at agents/rebase.md:51 (102 columns) was not changed by the delta.
