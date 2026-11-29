# Tech-lead report: batch ENG-176

Decision: no blockers, no untested hotspots. Draft PR opened.

- https://github.com/NicholasKChoi/code-factory/pull/250 (base main), new, head 93649db59c3aa1b36c79df48eea848290e655d42

## Merge risk
**medium** - changes a script CLI (new `base` subcommand and `record --sha`), backward-compatible, and a revert undoes it; no `criticalPaths` symbol touched.

## Review focus
- `scripts/discovery.sh:86-98` - a bad `--sha` or malformed `key=value` after partial parsing could write a half-updated `discovery.json` - check all validation runs before `entry.update` and the write - pinned by `tests/acceptance/test_discovery.py`: test_record_sha_that_is_no_commit_changes_nothing
- `scripts/discovery.sh:86-95` - storing an abbreviation or ref name would never equal the full ref SHA `due` compares - check the stored value is the resolved full SHA - pinned by `tests/acceptance/test_discovery.py`: test_record_sha_stores_the_full_commit_sha_of_an_abbreviation_or_ref_name

## Reviewed
`origin/main...eng-176-discovery-record-scanned-sha`: scripts/discovery.sh, pipelines/discovery.md, docs/guide.md, tests/acceptance/test_discovery.py; +88/-14.

## Notes
- Non-blocking: `record --sha -x` (a rev starting with a dash) is passed to `git rev-parse` as an option. The only caller is the pipeline, which passes the output of `discovery.sh base`, so there is no producer of such input.
- The ticket Source names no `GitHub issue #n`, so the PR body carries no Fixes or Refs line.

## Verdict
verdict: OPENED
pr: ENG-176 250 93649db59c3aa1b36c79df48eea848290e655d42 new
