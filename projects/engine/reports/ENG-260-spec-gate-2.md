# ENG-260 spec gate (report 2)

## Notes

- The ticket-lint run reported one warning, `sibling-overlap` with ENG-256. ENG-256 only calls `checks-evidence.sh` from `commands/manage.md` and does not edit the script, so the two can run in parallel. Judged and cleared.
- Grounding at `origin/main`:
  - `scripts/checks-evidence.sh:47` has `^[0-9a-f]{7,64}$`, and the "no current head" message is on line 48.
  - `scripts/declines.py:42` has `_HEX` at `{7,40}`.
  - `tests/acceptance/test_checks_evidence.py` exists and uses 40-digit heads (`A`, `B`, `C`). Its `stub_gh(head=...)` and the `test_8_failed_or_empty_gh_pr_view_fails_closed` table give a place for the new rows.
- The header comment of `scripts/checks-evidence.sh` states no length, so no doc becomes untrue. The grep found no other `7,64` site.
- The Depends-on ENG-252 (branch tip `c007227`, `needs_review`) is not needed to build this change, but it does no harm.
- Risk `standard` fits: there is no criticalPaths symbol or strongModelTriggers item, and the change is one regex. Diagrams, On merge, Input validation and Unverified assumptions are all fine.

## Verdict
verdict: READY
