# Simplify pass: ENG-084, ENG-087, ENG-089, ENG-086

Style sources and LESSONS.md loaded. Trims were format only (rewrap over-long lines, one stray blank
line in a list); no meaning, required-text row, or test-pinned wording changed. Nothing rebased, nothing pushed.

| task | new tip |
|------|---------|
| 1 eng-084-designer-target-occupants | 5379a2f65ea0e31ee3b563f1c8db0cc877e660c2 (rewrapped a long `templates/DESIGN.md` comment line) |
| 2 eng-087-implementer-runs-own-acceptance-specs | be232d7104589c1a286dc41bc797352baf8752f8 (rewrapped long lines in acceptance-test.md, implementer.md, manage.md, common.md; removed stray blank line in the Load list) |
| 3 eng-089-tech-lead-reachability-check | no change (369b561) |
| 4 eng-086-stale-body-path-by-script | no change (a0d25b2); wording pinned by test_manage_next_calls.py left untouched |

`python3 -m unittest discover -s tests/acceptance` was run after trimming in all four: 377, 377, 377, 379 tests, OK.
