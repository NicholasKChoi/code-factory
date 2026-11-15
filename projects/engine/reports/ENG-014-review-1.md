# ENG-014 review 1

Verdict: APPROVE. Branch eng-014-discovery-early-due-standalone-only, tip 2096f53.

## Blocking findings
None.

## Acceptance criteria
- milestone and docs not due under the stub (gh returns 7, `issue=5` mark, 24h interval, run just recorded): pass. Rows in `test_only_standalone_is_due_early_for_a_newer_issue` assert `(1, [])`.
- docs row advances the base after its record: pass. The test pushes a commit from a pusher clone and asserts the new sha differs from the recorded one, so the sha check passes and only the early-due rule keeps docs not due. The row can fail: widening early-due to docs at `scripts/discovery.sh:66` makes it `(0, ['docs'])`.
- standalone control is due: pass. It sets its own interval, record and watermark, with the same stub, and asserts `(0, ['standalone'])`.
- Mutation check per scanner: pass on the implementer's record (milestone widening fails the milestone row; docs widening fails the docs row). I did not re-run it, and I ran no acceptance tests. By reading, each row's setup makes the mutation visible.
- Pre-existing tests keep assertions: pass. The diff only adds a test and a CHANGELOG line.
- `commands.acceptance`: unverified by me (review runs none); the implementer records 235 OK.
- Lint: `bash -n`, `py_compile` and `shellcheck -S warning` pass here.
- Invariants: INVARIANTS.md has no entries that the diff touches; no regression.

## Chore check
No `scripts/discovery.sh` change; no owner-visible behavior change; no pre-existing assertion changed.

## Doc claims
The CHANGELOG sentence matches the test (only `standalone` due early; `docs` and `milestone` not due).

## Conventions
The new case follows the `subTest` and pusher-clone pattern of `test_docs_waits_for_the_base_to_advance` (`test_discovery.py:78-81`). It uses the existing helpers. It is a single table-style test, not copied blocks.

## Bot
No `reviewBot` block in REPO.md; skipped.

## Non-blocking notes
None.

## Coverage
Reviewed the full diff (CHANGELOG.md, tests/acceptance/test_discovery.py) against `scripts/discovery.sh`, the `fixture.py` helpers, and the ticket. No UI. Checked every `REPO.md` Every-diff item: the CHANGELOG entry exists, and no REPO.md field, format or state change is involved.
