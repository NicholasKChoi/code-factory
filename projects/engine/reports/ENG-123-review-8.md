# ENG-123 review (report 8)

**Verdict: REQUEST CHANGES** (three text-only findings; the script and its tests are sound)

- Branch `eng-123-rebase-script-agent-on-conflict` at ec47fc8, diff `origin/main...HEAD` (12 files). Full review, not delta mode.
- Scratch: `review-eng-123-rebase-script-agent-on-conflict` (removed after this report).
- Ticket Type Chore, risk high, Milestone none, so there is no design doc.

## Blocking findings

1. `agents/rebase.md:52-53` - checklist(Engine prompts: a step uses an input its launch does not provide) (text).
   - **What**: manage.md Rebases (line ~1472) launches the agent for the whole stack when the old tip is unknown, passing "the moved branch, its new tip, and the children", with no old tip. The agent's replay-base rule takes the lowest child's old parent tip from "the given old tip". Its only fallback ("take the commit below the PR's own commits") covers just "a base mismatch whose cause is the old tip". So the whole-stack launch has no rule for its first `git rebase --onto <new> <old-parent-tip>`.
   - **Why it matters**: the agent has to improvise a replay base. Guessing it is exactly the hazard the respecs closed: a base below the fork point replays the parent's commits as the child's own, and verify passes.
   - **Direction**: replace the sentence
     "On a base mismatch whose cause is the old tip, take the commit below the PR's own commits (`gh pr view <n> --json commits`) instead."
     with
     "On a base mismatch whose cause is the old tip, and on a whole-stack launch (no old tip given), take as the lowest child's old parent tip the commit below its PR's own commits (`gh pr view <n> --json commits`) instead."
   - **Facts kept**: the base-mismatch case; the `gh pr view <n> --json commits` source; "the commit below the PR's own commits".

2. `scripts/rebase.sh:46-48` and `agents/rebase.md:17` - contract (text).
   - **What**: the header says the `<outcome> <child>: ...` line is the "last line on exit 1, 3, or 4". The agent prompt calls it "its last line". The code contradicts both in two cases:
     - `stop` prints the line and then `exit`s. The EXIT trap `cleanup` (lines 119-126) prints `cleanup: checkout.sh remove ... failed: ...` after it when the remove fails.
     - On INT or TERM, `trap 'exit 1'` (line 128) exits 1 with no outcome line at all.
   - **Why it matters**: the agent is told to read the last line as the outcome. On a failed remove it reads the cleanup line instead.
   - **Direction (rebase.sh header)**: replace lines 46-48 with:
     ```
     #   <outcome> <child>: <cause>; unprocessed above: <child>... | none
     #                                   on exit 1, 3, or 4 (not when a signal ends the run), after the
     #                                   pushed lines and before any cleanup line; <child> is where it
     #                                   stopped and <outcome> is `failed`, `conflict`, or `base-mismatch`
     ```
     Facts kept: the line form; exits 1, 3, and 4; the meaning of `<child>`; the three outcome words.
   - **Direction (agents/rebase.md line 17)**: replace "and its last line," with "and its outcome line (a `cleanup:` line may follow it),". Facts kept: the `pushed` lines; the outcome line's form, which follows unchanged.

3. `commands/manage.md:1454` - contract (text).
   - **What**: "(it pushes each child, each push bounded at 30 s)" is not what `scripts/push.sh` does. The 30 s timeout applies per attempt, followed by a hard kill 5 s later. After an SSH timeout or a 128 exit, push.sh makes a second attempt over HTTPS with the same bound (push.sh lines 7-12 and 49-70). One push can therefore take about 70 s.
   - **Why it matters**: the sentence justifies the Bash timeout. The 600000 ms value is fine; the stated bound is wrong.
   - **Direction**: replace "(it pushes each child, each push bounded at 30 s)" with "(it pushes each child through `push.sh`, whose timeout is 30 s per attempt)". Facts kept: the script pushes each child; the 30 s figure.

## Spec gaps

None.

## Acceptance criteria

1. Clean stack: **pass**. `test_clean_stack_lands_each_child...` first asserts a2 is not under B, then checks ancestry, exact subjects per child, and that the printed lines equal the pushed tips.
2. Squash-merged parent: **pass**. A has two commits (a1, a2). `main..B == [b1, b2]` catches a replay of the merged commits. Both lowest bases (A and main) are subTest rows asserting exit 0.
3. Patch-identical drop: **pass**. Asserts `A..B == ["b1"]` and exit 0. The mutation "verify treats every drop as lost" is recorded as caught.
4. Conflict: **pass**. C and D are unchanged on origin, B is pushed and printed, the last line names C and "unprocessed above: D", and the exit code is 3.
5. Base-mismatch rows: **pass**. Nine rows each assert exit 4, an unchanged `for-each-ref` of origin, and stdout that is a single `base-mismatch` line. A separate sibling-PR test asserts exit 0.
6. Old-tip hotspot: **pass**. Three rows: stale-but-ancestor (with its precondition asserted), not on the new parent (preconditions asserted), and equal to the new parent tip.
7. Verify failure: **pass**. A post-rewrite hook adds an extra commit on C only. C and D are unchanged, B is pushed, exit 1, and the output says "verify: ... unprocessed above: D".
8. Non-lease push rejection: **pass**. An origin update hook refuses C. C and D are unchanged and the exit code is 1.
9. Lease: **pass**. The gh stub pushes a "moved" commit to C after the fetch. The test asserts "moved" survives on origin and the exit code is 1. If the stub's move failed, the test would also fail, so the precondition is self-checking.
10. Scratch removed on every exit: **pass**. One table with 7 rows (clean, conflict, mismatch, verify, rejected, lease, gh_fails). The rebase is aborted before removal on a conflict, but a test cannot observe that once the remove succeeds; the implementer notes this.
11. Exit codes: **pass**. The header gives 0/1/2/3/4. Usage errors are tested with no gh call and no worktree root. manage.md Rebases cites the same codes (checked by reading).
12. allow.sh: **pass**. The `test_allow_coverage` addition asserts one problem under the base rules and none under `--with-prs`.
13. manage.md callers and launches: **pass** on the caller inputs, the two skips, the launch-per-exit table, and the launch-after-return ordering. No prompt or doc says the agent runs on every rebase or is the only one that force-pushes. Finding 1 is a gap in the agent side of the whole-stack launch.
14. Pre-existing tests and lint: **pass** for tests, which keep their assertions; the only edit is the allowed rule-list addition. `commands.lint` ran clean (shellcheck present). `commands.acceptance` across the suite is **unverified**: review does not run it, and the implementer ran only `test_rebase`, `test_allow_coverage`, and `test_fetch_wording`.
15. No INVARIANTS regressions: **pass** (below).

## Invariants touched

- **Merging stays gated**: holds. `rebase.sh` calls only `gh pr list` and pushes through `push.sh` with an explicit lease. It has no create, ready, merge, or base edit.
- **Rules agree across agents**: holds, apart from findings 1 and 2. A grep of agents/, commands/, pipelines/, references/, docs/, and README for force-push, "only agent", and rebase-agent launches found every statement consistent: tech-lead.md names the script or the agent; init.md, upgrade.md, and allow.sh agree on the `--with-prs` group.
- **Plugin paths stay portable**: holds (`${CLAUDE_PLUGIN_ROOT}/scripts/rebase.sh` in manage.md, rebase.md, and tech-lead.md).
- **State upgrades / No owner answer is lost**: not touched.

## Checklist and conventions

- **spec-checklist**:
  - Key surfaces: `openPRs.<PR>.headSha` is used as named.
  - Out of scope: the script does no conflict resolution, base or footer repair, sibling rebases, or merge.sh change.
  - No invented constant: the 600000 ms timeout and `--limit 100` match existing usage.
  - Naming: fine.
  - Engine invariants: as above.
- **REPO.md Review checklist, Every diff**:
  - No REPO.md field or state format change, so no migration is needed.
  - `${CLAUDE_PLUGIN_ROOT}` is used.
  - CHANGELOG has an entry, and its clauses match the branch.
  - Rules-agree grep: done.
- **Scripts section**:
  - The usage header matches the parsing and the exit codes.
  - Every git command runs with `-C "$dir"` on the scratch, which is set only from checkout.sh's `created` line.
  - Every input to the destructive step (the force push) fails closed: checkout, fetch fallback, gh, stack check, rev-parse, merge-base (rc > 1 means failure), rev-list, rebase, verify, and HEAD. There is no `|| true`. The LESSONS fail-closed rule holds.
  - gh stderr goes to a per-process `mktemp` (TMPDIR lesson).
  - `set -uo pipefail` without `-e` matches the explicit-check siblings `merge.sh:31` and `pr.sh:29`.
- **Engine prompts section**: finding 1.
- **Tests**:
  - The ScratchCase plus gh-stub style follows `test_lock.py` and `test_merge.py`.
  - Re-calling `self.setUp()` per subTest follows `test_merge_message.py:340`.
  - Mismatch, scratch, and REPO.md cases are tables.
  - The tests avoid git wording: the conflict regex matches only the file name, per the LESSONS entry.
  - Every test checks a changed state or asserts its precondition. None found that cannot fail.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- `README.md:49`: "(the rebase agent steps in on a conflict)" is true but incomplete. The agent also runs on a base mismatch, an unknown old head, and post-merge bookkeeping. Optionally write "(the rebase agent steps in when it stops or cannot run)".
- `docs/guide.md:149`: the PR row lists the agent's launches but leaves out the unknown-old-head launch. The agents-table row at line 286 does cover it ("or could not run").
- `scripts/rebase.sh:262-279`: when every own commit of a child is dropped as already applied, verify passes and the child is force-pushed equal to its new parent, leaving an empty PR. The pre-replay `n > 0` check does not catch this. It is rare and arguably correct, but the manager gets no signal.
- `scripts/rebase.sh:172-178`: an uncaught Python exception in the stack check exits 1 and is reported as base-mismatch with an empty cause. This fails closed (nothing is pushed), but the agent gets a launch with no explanation.
- The scratch name `rebase-<parent>` is sanitized, so `release/x` becomes `rebase-release-x`. The agent's `rebase-<bottom branch>` is not sanitized and would be refused by checkout.sh for a branch containing `/`. This is pre-existing, and the manage.md "same scratch" claim holds for slash-free branch names.

## Coverage

- **Read in full**:
  - `scripts/rebase.sh`
  - `tests/acceptance/test_rebase.py`
  - every diff hunk in `commands/manage.md`, `agents/rebase.md` (whole file), `agents/tech-lead.md`, `commands/init.md`, `commands/upgrade.md`, `docs/guide.md`, `README.md`, `CHANGELOG.md`, `scripts/allow.sh`, `tests/acceptance/test_allow_coverage.py`
- **Read for comparison**:
  - `scripts/push.sh`
  - the `checkout.sh` header and its scratch, warn, and created paths
  - `tests/acceptance/fixture.py`
  - REPO field readers in `discovery.sh` and `checkout.sh`
- **Ran**: `commands.lint`, clean.
- **Not run (role rules)**: acceptance tests. The mutation record (63 breaks, 0 misses) was judged from implementer report 7.
