# Discovery: standalone, 2026-12-23

Window: after base sha 5351180519d178bd78d64707de780835537982d9, to origin/main 7eca17bf2b9eb274bb9e0045fee338f12180e21b.

## Checked
- CI: last 30 base-branch runs. One failure (51193700540, e6cba9ea), already fixed by the later passing run 51193842244 (the watermark). No open base failure, no flake pair. Nothing to file.
- Issues: `discovery.py uncovered` (exit 0) printed `398`. One item below.
- Dependencies: Dependabot alerts disabled (HTTP 403), skipped. No outdated-package check (no package manifest; Python stdlib scripts).
- New debt: no TODO/FIXME/HACK/XXX lines added since the last SHA.
- Lint drift: skipped. Lint is a mix of bash -n, py_compile, shellcheck, and CI covers it on every base run (all green); no checkout made.

## Items

1. GitHub issue #398: a PR un-drafted by Auto-merge whose squash merge then fails on a conflict is stranded in `awaiting_merge` and never rebased
   - Pipeline: standalone bug. Priority: medium. Confidence: standard.
   - Evidence: issue #398 (observed in another repo: PRs un-drafted, merge failed after main moved, both DIRTY). `scripts/reconcile.py` selects `behind` only for `in_review` rows. `scripts/rebase.sh` line 332-333: `[[ $row_status == in_review ]] || refused=1` then `stop base-mismatch ... "graph row status is '$row_status', not in_review"`. The code matches the issue's description.
   - Why standard, not high: the fix has two reasonable shapes (return the row to `in_review` on a merge conflict, or let reconcile and rebase accept an auto-merge-undrafted row), and the `awaiting_merge` guard protects a human reviewer, so the owner may want a say.
   - Why it matters: Auto-merge strands its own PRs and hands the owner a manual rebase.

## Not work
None.

## Watermarks
ci=51434685647
issue=398
alerts=none
