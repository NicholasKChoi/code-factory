# ENG-072 spec gate 5

Verdict: **READY**

Read at origin/main fc8d420 and the branch checkout (tip 6f718ae, still the pre-rework code).

## Review gap closed

Review 1 found that parallel research launches (one id, one agent) all got the same path, because `report` only reads. The count form closes it:
- `report <id> <agent> [count]` prints `count` consecutive paths. The research paragraph (manage.md:370-375 on the branch) calls it once and hands the k-th path to the k-th launch.
- A parallel set of one id and one agent is the only same-agent, same-id parallel set. I checked the manage.md launch points: review and acceptance-test use different agents, and batch, suite, and simplify launches have distinct ids. An `n` tied across different agents is harmless, since no route compares them.
- Tests: a count-3 case (distinct, consecutive, starts at the one-path `n`, no file created), bad counts (0, negative, non-number) exit 2, and a text-presence check that the research launch uses the count form.

The narrowed kind group (`[a-z][a-z-]*`) fixes the `ENG-1` vs `ENG-1-2-x-9.md` collision noted in review. I checked it against `agents/`: every agent name fits, and so does `stale-body` (`pr-12-stale-body-3`). It also excludes `batch-ENG-1-ENG-3-simplify-2.md` for id `batch-ENG-1`. The branch's `numbered` still uses `(.+)`, so this is rework the ticket assigns.

## Checks

- Item 16 (a test per hotspot decision): the table in Context maps each decision to a test. This includes count, name rule, and manager prose (text-presence test, scoped per section). Pass.
- Contract: complete. Arguments, output, name rule, exit codes (including a bad count), and the manager's failed-call behavior are all stated. Header and exit-line updates are in Scope. Pass.
- Existing tests: the `test_next.py` cases are covered by the renumbering rule. No other test depends on report numbering (the review grep found none).
- Open questions: none. Dependency ENG-073 is already in main (allow.sh `next.sh *`). Docs (common.md, manage.md, header, Mode next) are in Scope. Criteria are behavior-based and carry no stale counts. Pass on items 1-15.

## Notes (non-blocking)

- The research count is "the number of decision questions". manage.md:384 skips research on a question a gate report already researched, so the count should be the number of research launches actually made. A larger count only leaves unused `n` values, which is harmless because `n` need not be contiguous. The implementer can word it as the number of launches.
- "Positive integer" does not say whether `007` or `+3` is accepted. Pick digits-only, no sign. Any choice is safe.
