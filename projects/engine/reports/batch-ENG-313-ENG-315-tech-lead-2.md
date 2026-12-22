# Tech-lead report: batch ENG-313-ENG-315

Decision: no blockers, no untested hotspots. Two standalone draft PRs opened against main (no stacking; each diff contains only its own task).

## PRs
- https://github.com/NicholasKChoi/code-factory/pull/382 (base main), new, head cc924c4343a8f601aac890c49c7d2aa41dbaf395
  - Merge risk: **medium** - changes the accepted input of a CLI (`merge.py run` and `decline` now exit 2 on `\r`), backward-compatible for every well-formed caller, and a revert undoes it.
  - Review focus: No hotspots: a two-condition tightening of existing checks, pinned by the new model rows `usage-trailer-cr` and `usage-detail-cr`, which assert exit 2 and the stderr text.
- https://github.com/NicholasKChoi/code-factory/pull/383 (base main), new, head b5b82a9d3a02d4d41ea0fe21a7eb3ca2bec24bc5
  - Merge risk: **medium** - changes a documented exit code of a CLI (missing `reports/` goes from 1 to 0), which the retro gather reads as a zero report; a revert undoes it.
  - Review focus: No hotspots: one added `except FileNotFoundError` ahead of the existing `OSError` handler, pinned by `test_missing_reports_dir_prints_zero_report` and `test_reports_that_is_a_file_exits_1`.

## Reviewed
- eng-313-merge-trailer-cr: 1 commit, scripts/merge.py plus model rows and test (+16/-2).
- eng-315-drive-cost-no-reports-dir: 1 commit, scripts/drive-cost.py and its test (+17/-10).
- No criticalPaths symbol touched; no invariant touched.

## Notes
- merge.sh historical impl still accepts `\r`; the test removes the sh-impl rows for the two new cases (stated in a test comment). Non-blocking.
- Scratch was created with the branch list in the order 315, 313, 315; harmless since both are independent against main.

## Verdict
verdict: OPENED
pr: ENG-313 382 cc924c4343a8f601aac890c49c7d2aa41dbaf395 new
pr: ENG-315 383 b5b82a9d3a02d4d41ea0fe21a7eb3ca2bec24bc5 new
