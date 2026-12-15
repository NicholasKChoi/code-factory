# ENG-232 spec-gate report 2

Base origin/main 7154c9a. ticket-lint printed no errors. Its warnings are sibling-overlap with ENG-223, ENG-224, ENG-225 and ENG-228 on `README.md` and `commands/manage.md`, and review-only on criterion 4, which is allowed because manage.md is prose no test runs.

Checked and fine: `commands/manage.md` is 175156 bytes at the base. `MANAGE_LIMIT = 175146` and `test_manage_md_is_within_its_limit` exist in `tests/acceptance/test_load_budget.py` and fail at the base. Risk `standard` fits: no criticalPaths symbol is touched. The Invariants field is plausible. Unverified assumptions `none` is right. A search of `agents/`, `pipelines/`, `references/`, `docs/` and `README.md` for references to manage.md section titles found only the generic pointer in `references/common.md:320` (Plugin script calls). Scope's rule to keep every heading covers it.

## Notes

- Criterion 4 says a missing record "is a `test` finding". That is review-severity jargon in a ticket criterion. Say "a review blocker" or name the review verdict.
- The trim happens in parallel with the in_review PRs. Each of them rebases onto the new base, so the trim only helps if they pick it up.

## Spec gaps

- Scope and Context (headroom) - The ticket fixes the headroom at "MANAGE_LIMIT minus 300 bytes so the open PR that grows the file by about 97 bytes still fits". Two open PRs grow manage.md. ENG-225 (`origin/eng-225-drive-end-classify`) is 175253 bytes, +97 over the base. ENG-228 (`origin/eng-228-remote-control-docs`) is 175561 bytes, +405 over the base. After a 300-byte headroom trim, ENG-228 alone lands at 174846 + 405 = 175251, which is over the limit. Both together are +502. An implementer cannot tell whether "fits" covers ENG-228 or whether ENG-228 must trim itself, so the stated goal that every open PR's acceptance run goes green is unmet. Fix: set the target by rule, not by "about 97". Either require the trimmed size to be at most `MANAGE_LIMIT` minus the combined growth of every open PR that touches manage.md, which is 502 bytes plus a margin today, or state that ENG-225 and ENG-228 each trim or lower their own text. Then update the Context and the LOC estimate (300 to 600 bytes) to match.
- Acceptance criterion 1 - It pins "175156 bytes" and "at least 300 bytes under". These are a stale-prone number and a guessed margin with no design source. Fix: replace them with the rule from the previous gap, for example "at most `MANAGE_LIMIT` minus the stated headroom", and "the test fails at the base" without the byte count. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=1
