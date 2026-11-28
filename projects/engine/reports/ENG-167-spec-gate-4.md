# ENG-167 spec gate 4

Verdict: NEEDS_SPEC

Lint: no errors. One warning (Open questions is not none). The open question is a follow-up about milestone PRs that are never rebased. It does not decide main-path behavior, so it can stay.

I read code at `origin/main`. ENG-166 only touches the `docs/guide.md` PR row and `agents/rebase.md`.

## Gaps

1. **Untested hotspots (item 16, risk high) - unmarked.**
   - Missing: the order of operations has no test. Batch gate step 4 must rebase before it starts babysitting, on both paths. The Mode `babysit` FIXED bullet must run Rebases before it restarts the wait. The script call must come after the last tip record. The two Scenario criteria (the "corrected Batch gate step 4 ..." and "FIXED runs Rebases before restarting its wait" criteria) can only be met by a reviewer reading `commands/manage.md`.
   - The script's `update-push`, `fixed`, and `merge` rows are fixed skips. Their correctness ("This holds only once step 4 runs Rebases before it starts babysitting") rests entirely on that prose order. The script test cannot fail if the order is wrong, which is the stale-head failure the ticket exists to prevent.
   - Why an implementer would guess: nothing fails when the order is wrong, and tech-lead returns NEEDS_SPEC for an untested hotspot.
   - Proposed fix: move the order into code the prose calls. For example, `babysit-start.sh` also decides the start for `update-push` and `fixed`. It takes the lowest pushed or FIXED PR and the children with their tips, and checks every listed PR's recorded `headSha` against its tip, not only the lowest child's. Then add test rows that fail when any recorded head is stale. Prose then only calls the script after Rebases. Alternatively, design the need out: have step 4 call the script once, after Rebases, as the only start. Either way, each hotspot needs a criterion naming a test that fails when the ordering logic breaks.

2. **Denied call on callers that never needed it (Scope, Rebases prose and CHANGELOG) - unmarked.**
   - Missing: the ticket calls the script for every caller but base-behind, including `update-push`, `fixed`, and `merge`. Those three always return `skip`.
   - On a machine that has not re-run `allow.sh`, each of those Rebases runs now hits a denied call and, per Plugin script calls, a handoff item.
   - Today they raise nothing. The CHANGELOG line "Until then the call is denied and nothing starts, as today" is wrong: the denial adds a handoff to every ordinary update-push, FIXED, and Auto-merge rebase, and every drive pass would nag until the owner acts.
   - Proposed fix, one of these two:
     - call the script only for the `direct` caller, and keep the table's skip rows as documentation or script-side test rows; or
     - say a denied call for `update-push`, `fixed`, or `merge` starts nothing and raises no handoff or `issue:` line, and only a `direct` denial reaches the owner.
   - Correct the CHANGELOG wording to match.

3. **Script contract (Scope, usage and exit codes) - mechanical.**
   - Missing: whether the graph is read when decision rules 1 to 3 skip. The text says "Only a start reads the checkpoint", which implies the graph is always read. Exit 1 also lists "a child with no graph row or no PR".
   - Why an implementer would guess: with `babysit` false or a covered caller, a child with no row could be a skip or exit 1. The test rows "babysit false prints a skip for every caller" and "each exit has a case" can then disagree.
   - Fix: state the order of reads. Name the decision rules that need the graph, and say a skip happens before the graph is read, or after. Add a criterion row for `babysit` false with an unreadable or missing graph row, with the expected exit.

## Notes (non-blocking)

- `in-flight` definition: the script skips on any `--in-flight` PR. A walk already past the rebased children (for example, at a PR above them) will not wait on the new heads. The prose says "PR of the stack whose babysitting started and has not returned". Consider requiring the in-flight PR to be at or below the lowest child.
- A rebase agent that aborts partway makes the lowest recorded child no longer the lowest PR of the stack. The lowest-recorded rule would then start mid-stack. Say whether to pass only an unbroken run from the bottom.
- Scope's search for tests of this behavior is correct. `test_pass_context.py:232` pins only the `pass-context.sh` and `drive-cost.py` rules, not the whole set. `test_allow_coverage.py` checks every prompt call has a rule, so it fails until `allow.sh` is edited, as the ticket says.
- Docs found by search, all already in Scope: `commands/manage.md` Rebases exit 0 bullet ("launch no agent, except"), Batch gate step 4 (lines ~1424 to 1434), Mode `drive` intro, Mode `babysit` intro, and the pass-context sentence at ~247 with `scripts/pass-context.sh` lines 14 and 15. Also `scripts/allow.sh` header, `commands/init.md:178`, `commands/upgrade.md` lines 38, 47, and 55 to 66, and the `docs/guide.md:150` PR row. `agents/`, `pipelines/`, `references/`, and `README.md` hold no statement of when babysitting starts.
- The `manage.md` line 168 `rebase #41-#43` user command is another `direct` caller. Name it in the caller table.
- Items 1, 4 to 15 (except as above), and 17 pass. Invariants named match the `Paths:` globs. No settled decision is left open.
