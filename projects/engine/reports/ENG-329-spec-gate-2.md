# ENG-329 spec-gate

Read at `origin/main` (3d08a86): `scripts/verdict.py`, `tests/acceptance/test_verdict.py`, the report tests of the library callers, `commands/manage.md` Rules, `references/common.md` Verdict block, and GitHub issue #301.

The ticket is buildable as written.

- **Scope and contracts**: the named functions, callers and messages match the code. The only scripts that handle the `## Verdict` heading are in `scripts/verdict.py`.
- **Source**: the headless reports the issue cites that are still headless (ENG-173-review-3, ENG-180-review-8, ENG-195-review-14, ENG-198-review-16, ENG-203-ticket-3) each end in a block set off by a blank line, so the last-paragraph rule finds it. ENG-203-ticket-3 stays unparsed because of `risk: unchanged`, which Scope leaves out.
- **Existing tests**: the unparsed cases found in `test_verdict.py`, `test_rework.py`, `test_run_pass.py`, `test_babysit.py` and `test_rebases.py` have no headless block, so their results do not change.
- **Lint**: no errors. The one `review-only` warning is on prose (`references/common.md` and the script header), where review is the allowed proof.
- **Risk**: `standard` holds. Every report that parses today parses the same way, and the reason `commands/manage.md` routes on is unchanged.

## Notes

- Criterion 3, fence case: put a blank line between the unclosed fence opener and the block. Without it, the opener is part of the last paragraph, the first-line check rejects it, and removing the fence check would not fail the test.
- The header's Required fixes paragraph also says "before `## Verdict`". When updating the header, say once that for a headless block this means before the block.

## Verdict
verdict: READY
