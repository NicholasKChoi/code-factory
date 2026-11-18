# ENG-086 spec gate, report 2

Verdict: READY

Read at origin/main (fetched). Checked: tech-lead.md failed-PATCH step (lines 94-96 under "## No blockers or untested hotspots: open the stacked drafts"), manage.md Stale PR body (1206-1240), scripts/next.sh header and argument rules, tests/acceptance/test_manage_next_calls.py, drive-loop.sh and test_drive_loop.py glob users, TASK-GRAPH overlap, REPO.md criticalPaths.

Findings that hold up the ticket: none.

- Grounded: the quoted "next free number (never overwrite" text exists at tech-lead.md:95. `next.sh <PROJECT_DIR> report pr-<n> stale-body` is accepted (agent matches `[a-z][a-z-]*`, id has no `/`). The counter counts `pr-<n>-stale-body-<k>.md`, and id `pr-1` does not count `pr-12-...` files because the kind must start with a letter.
- manage.md "keep the highest `<k>`" and the supersede rule still hold under a shared counter (higher n is newer). No doc says `<k>` counts per PR from 1; the Scope grep and the doc criterion are consistent with that. `drive-loop.sh` and `test_drive_loop.py` glob `pr-*-stale-body-*.md` and use `-1`, unaffected.
- Risk standard is right: tech-lead.md is not a criticalPaths entry. No open ticket removes or replaces this text (ENG-089 and ENG-091 are draft edits to other tech-lead sections).

Notes (non-blocking):
1. `test_an_item_moved_to_another_section_is_missing` picks its decoy section from `("## Graph", "### Files")`, which do not exist in tech-lead.md, so the new moved-text case needs the decoy heading chosen per file. The ticket already allows a sibling test file; the implementer should pick the decoy from the headings of the file under test.
2. Criterion 3 says "a test or the section check pins that statement". Prefer one row in the required-text table so the failed-call rule is pinned by a test, not left optional.
3. The call-failure path (no file written) leaves manage.md's "when tech-lead returns with a failed rewrite" check with no file to find. The manager then has no record that the body is stale. This is edge behavior (next.sh failing), so it can stay, but a one-clause statement in manage.md Stale PR body (a reported failed rewrite with no file is reported to the owner as needs-you) would close the loop. The ticket's Scope says manage.md only changes where the shared counter makes text untrue, so this is optional.
4. The "does not hold the next free number rule" assertion in criterion 1 is a negative prose check; fine, since it is doc wording.
