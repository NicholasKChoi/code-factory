# Simplify report: ENG-088 (eng-088-simplify-must-run-skill)

simplify-proof: eng-088-simplify-must-run-skill commit 05d2120ac55b61fd9ba9e63bd401cda55fff1367

Final branch tip: 05d2120ac55b61fd9ba9e63bd401cda55fff1367 (was f79fba55f165290b0cbf3f22c322c17dd55c9ef9). Nothing pushed.

Loaded common.md, LESSONS.md, styleSources (CLAUDE.md, common.md, upgrade.md). Ran the /simplify skill via the Skill tool; it launched 4 cleanup agents (reuse, simplification, efficiency, altitude) over `git diff aa5e663..HEAD`.

## Applied
- Deduplicated `proof_header_exit_codes` (test_manage_next_calls.py) into `header_exits` from test_simplify_proof.py (flagged by 3 of 4 agents). Commit 05d2120.

## Tests
- `python3 -m unittest discover -s bot/tests`: OK (83, 21 skipped, no discord.py).
- The two touched acceptance files (test_manage_next_calls, test_simplify_proof): OK. Not the full acceptance suite.

## Skipped (judgement or out of scope)
- Add `next.sh simplify-proof` instead of a new allow.sh script / generate allow lists: changes ticket design and shared permission infrastructure.
- `skill` proof kind is not verifiable (any text passes), `no-change` substring check: design of the ticket's contract; possible correctness concern for review/tech-lead.
- Per-member simplify instead of lowest-missing-through-top relaunch; "record the tips" stated several times in manage.md: behavior/prose changes beyond a quality trim.
- Table-folding of test cases, trimming REQUIRED Exit rows and the allow-list prose test, setUpClass fixture, moving helpers to fixture.py, bash prologue into Python, script header vs manage.md duplication: minor, deferred to keep the ticket's reviewed shape.
