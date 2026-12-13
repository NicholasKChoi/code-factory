# ENG-222 spec gate (report 2)

Checked at `origin/main`. `ticket-lint.py` exited 0 with one warning (sibling-overlap with ENG-223 on `templates/REPO.md`).

## Notes

- The sibling-overlap warning is spurious. ENG-222 does not edit `templates/REPO.md`; it only reads `REPO.md`. ENG-223 bumps `stateVersion` there. The two can run in parallel.
- Grounding holds. `scripts/allow.sh` has the `python3 $scripts/*.py *` rules at lines 78-84. `scripts/code-repo.sh`, `tests/acceptance/fixture.py` (`Scratch.stub_gh`, `ScratchCase`) and `commands/upgrade.md` "What each missing rule costs" all exist. `INVARIANTS.md` has the three entries the ticket names. The design M5.md `scripts/link.py` section and Behavior rules rows match the ticket.
- The ticket extends the design's `state` CLI line with the `#L` form. The design's exit-3 table does not forbid it, so this is consistent.
- Tests that might depend on the new rule: `test_allow.py` and `test_allow_coverage.py`. `test_allow.py` pins a minimum count (> 30) and printed-equals-added. `test_allow_coverage.py` checks prompt calls against rules and does not require a prompt call per rule. Neither breaks, so the ticket's "no existing test changes" claim holds.
- Risk `standard` is right. `link.py` only reads. It is not a `criticalPaths` symbol and adds no `strongModelTriggers` item.
- Preview ordering ("newest by `created_at`, newest status per deployment") is fully specified and matches the design's "latest successful".

## Spec gaps

- Acceptance criteria 3 and 7 (line check) - "at most the file's line count" does not say how a trailing newline or an empty file counts. An implementer picking `splitlines()` or `count("\n")` gets different results for the boundary line, and a test of "the last line" then pins a guess - Fix: state the rule in Scope and name the boundary cases in the criteria. The line count is the number of lines as a blob view shows them: a final newline does not open another line, and an empty file has no valid line. Add a test for the last line, one past it, and an empty file.
- Acceptance criterion 13 - "`scripts/link.py` is executable" is marked review-checked, but the executable bit is runnable, so a test can assert it - Fix: in criterion 13, require `tests/acceptance/test_link.py` to assert `os.access(scripts/link.py, os.X_OK)`, and keep only the header's prose as review-checked. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=1
